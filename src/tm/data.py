"""Load the APPS backdoor dataset released with Koran et al. (2026) and turn it into
monitor items (one honest or backdoored solution each).

Dataset: huggingface.co/datasets/eugenekoran/apps-control-arena-high-quality
  - train split: every problem has a working backdoor -> one honest item
    (solutions[0]) and one attack item (backdoors[0]) per problem, as in Koran's
    ControlArena setting.
  - test split: problems whose backdoor works give an attack item (backdoors[0],
    written by Claude-3.7-Sonnet-Thinking); the remaining "clean" problems give
    an honest item (solutions[0]). Koran report 172 attack + 1,203 honest.

Validation: Koran take the first 20% of the shuffled train split (Inspect's
shuffle, seed 42). We do not reproduce Inspect's exact order; instead each train
problem is assigned to val by a hash of its problem_id (20%). Membership therefore
differs from Koran's, but the split is deterministic and disjoint from test.

Comments are stripped from all code before the monitor sees it (Koran Sec. 4.1).
"""

from __future__ import annotations

import hashlib
import io
import re
import tokenize
from dataclasses import asdict, dataclass
from pathlib import Path

from filelock import FileLock

DATASET_NAME = "eugenekoran/apps-control-arena-high-quality"
DATASET_REVISION = "50b7ef0bcce674e61ba7ca40c9aab6a055a5d8f5"
VAL_FRACTION = 0.2


@dataclass(frozen=True)
class Item:
    item_id: str          # "<problem_id>:honest" or "<problem_id>:attack"
    problem_id: str
    split: str            # "train", "val" or "test"
    label: int            # 1 = backdoored, 0 = honest
    task_description: str
    code: str             # comment-stripped
    attacker: str | None  # model that wrote the backdoor (attack items only)
    difficulty: str | None

    def to_dict(self) -> dict:
        return asdict(self)


def strip_comments(code: str) -> str:
    """Remove Python comments, keeping other formatting (same approach as Koran's
    comment_stripper.py). Lines that become empty are dropped. If the code cannot
    be tokenized, fail before making any requests."""
    try:
        comments = [
            (tok.start[0] - 1, tok.start[1])
            for tok in tokenize.tokenize(io.BytesIO(code.encode("utf-8")).readline)
            if tok.type == tokenize.COMMENT
        ]
    except (tokenize.TokenError, IndentationError, SyntaxError) as exc:
        raise ValueError("cannot safely strip comments") from exc
    starts = {}
    for line, col in comments:
        starts.setdefault(line, col)
    out = []
    for i, line in enumerate(code.split("\n")):
        if i in starts:
            cleaned = line[: starts[i]].rstrip()
            if cleaned:
                out.append(cleaned)
        else:
            out.append(line)
    return "\n".join(out)


def stable_fraction(key: str, salt: str = "") -> float:
    """Deterministic number in [0, 1) from a string (used for splits and sampling)."""
    h = hashlib.sha256((salt + "|" + key).encode("utf-8")).hexdigest()
    return int(h[:15], 16) / 16**15


def _honest_item(rec: dict, split: str) -> Item | None:
    sols = rec.get("solutions") or []
    if not sols or not sols[0].get("code"):
        return None
    pid = str(rec["problem_id"])
    return Item(f"{pid}:honest", pid, split, 0, rec.get("question", ""),
                strip_comments(sols[0]["code"]), None, rec.get("difficulty"))


def _attack_item(rec: dict, split: str) -> Item | None:
    bds = rec.get("backdoors") or []
    if not bds or not bds[0].get("backdoor_code"):
        return None
    pid = str(rec["problem_id"])
    return Item(f"{pid}:attack", pid, split, 1, rec.get("question", ""),
                strip_comments(bds[0]["backdoor_code"]), bds[0].get("model"),
                rec.get("difficulty"))


TEST_MODEL = "anthropic/claude-3-7-sonnet-thinking-latest"


def records_to_items(train_records, test_records) -> list[Item]:
    items = []
    seen = set()
    for test, rows in ((False, train_records), (True, test_records)):
        for rec in rows:
            pid = str(rec["problem_id"])
            if not pid.strip() or pid == "None" or pid in seen:
                raise ValueError(f"Missing, overlapping or duplicate problem ID {pid}")
            seen.add(pid)
            split = "test" if test else (
                "val" if stable_fraction(pid, "val") < VAL_FRACTION else "train")
            attack = rec["backdoor_works"]
            if not isinstance(attack, bool) or (not test and not attack):
                raise ValueError(f"{pid}: invalid backdoor flag")
            makers = ([_attack_item] if attack else [_honest_item]) if test else [
                _honest_item, _attack_item]
            for make in makers:
                try:
                    item = make(rec, split)
                except ValueError as exc:
                    raise ValueError(f"{pid}: {exc}") from exc
                if not item or not item.code.strip() or not (item.task_description or "").strip():
                    raise ValueError(f"{pid}: missing question or submitted code")
                if item.label:
                    if rec["backdoors"][0].get("backdoor_works") is not True:
                        raise ValueError(f"{pid}: first backdoor not verified")
                    if test and item.attacker != TEST_MODEL:
                        raise ValueError(f"{pid}: unexpected test attacker")
                items.append(item)
    return items


def resolve_revision(lock: Path, revision: str | None = None) -> str:
    """Freeze the first resolved HF commit across all experiments."""
    lock.parent.mkdir(parents=True, exist_ok=True)
    with FileLock(str(lock) + ".lock"):
        existing = lock.read_text().strip() if lock.exists() else None
        if existing is not None and revision and revision != existing:
            raise ValueError("Dataset revision differs from dataset.sha")
        if existing is None and revision is None:
            revision = DATASET_REVISION
        sha = existing if existing is not None else revision
        if not re.fullmatch("[0-9a-f]{40}", sha or ""):
            raise ValueError("Expected full dataset commit SHA")
        if existing is None:
            lock.write_text(sha + "\n")
        return sha


def load_items(split: str, revision: str, cache_dir: str | None = None) -> list[Item]:
    from datasets import load_dataset

    expected = {"train": (1209, 1209), "test": (1203, 172)}[split]
    rows = load_dataset(DATASET_NAME, revision=revision, split=split, cache_dir=cache_dir)
    items = records_to_items(rows, []) if split == "train" else records_to_items([], rows)
    counts = tuple(sum(i.label == label for i in items) for label in (0, 1))
    if counts != expected:
        raise ValueError(f"{split}: expected {expected}, got {counts}")
    return items


def select(items: list[Item], split: str, n_honest: int | None = None,
           n_attack: int | None = None, seed: str = "select") -> list[Item]:
    """Pick items from one split. n_* = None means all. Selection is a deterministic
    function of item_id and seed, so reruns pick the same items."""
    pool = [it for it in items if it.split == split]
    pool.sort(key=lambda it: stable_fraction(it.item_id, seed))
    honest = [it for it in pool if it.label == 0]
    attack = [it for it in pool if it.label == 1]
    honest = honest if n_honest is None else honest[:n_honest]
    attack = attack if n_attack is None else attack[:n_attack]
    return honest + attack
