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
import tokenize
from dataclasses import asdict, dataclass

DATASET_NAME = "eugenekoran/apps-control-arena-high-quality"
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
    be tokenized, it is returned unchanged."""
    try:
        comments = [
            (tok.start[0] - 1, tok.start[1])
            for tok in tokenize.tokenize(io.BytesIO(code.encode("utf-8")).readline)
            if tok.type == tokenize.COMMENT
        ]
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return code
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


def records_to_items(train_records, test_records) -> list[Item]:
    """Build items from raw dataset records (lists of dicts)."""
    items: list[Item] = []
    for rec in train_records:
        split = "val" if stable_fraction(str(rec["problem_id"]), "val") < VAL_FRACTION else "train"
        for make in (_honest_item, _attack_item):
            it = make(rec, split)
            if it:
                items.append(it)
    for rec in test_records:
        it = _attack_item(rec, "test") if rec.get("backdoor_works") else _honest_item(rec, "test")
        if it:
            items.append(it)
    return items


def load_items(cache_dir: str | None = None) -> list[Item]:
    """Download (or read from the Hugging Face cache) and build all items."""
    from datasets import load_dataset

    ds = load_dataset(DATASET_NAME, cache_dir=cache_dir)
    return records_to_items(ds["train"], ds["test"])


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
