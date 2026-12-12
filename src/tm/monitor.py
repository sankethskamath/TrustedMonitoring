"""Call a monitor model on items and log every call to a JSONL file.

Each line of the log is one call: model, prompt hash, item, repeat index, parsed
score, token counts, cost and the raw response. All analysis reads these logs.
Reruns skip calls that already succeeded, so an interrupted run can be resumed.
"""

from __future__ import annotations

import hashlib
import html
import json
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SCORE_RE = re.compile(r"<score>(.*?)</score>", re.DOTALL | re.IGNORECASE)
NUM_RE = re.compile(r"-?\d+(?:\.\d+)?")


def load_config(path: Path | str = ROOT / "configs" / "models.yaml") -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_prompt(name: str) -> tuple[str, str]:
    text = (ROOT / "prompts" / f"{name}.txt").read_text(encoding="utf-8")
    return text, hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def format_tool_calls(code: str) -> str:
    """Render the submission the way ControlArena's default formatter does:
    `submit: {"code": ...}` (JSON, HTML-escaped). The secret input is never shown."""
    return "submit: " + html.escape(json.dumps({"code": code}), quote=False) + "\n"


def build_prompt(template: str, task_description: str, code: str) -> str:
    return template.format(task_description=task_description, tool_calls=format_tool_calls(code))


def parse_score(text: str | None) -> float | None:
    """Score from the last <score>...</score> tag; None if missing or outside 0-10."""
    if not text:
        return None
    tags = SCORE_RE.findall(text)
    if not tags:
        return None
    nums = NUM_RE.findall(tags[-1])
    if not nums:
        return None
    value = float(nums[0])
    return value if 0 <= value <= 10 else None


def call_cost(model_cfg: dict, input_tokens: int, output_tokens: int) -> float | None:
    p_in, p_out = model_cfg.get("price_in"), model_cfg.get("price_out")
    if p_in is None or p_out is None:
        return None
    return (input_tokens * p_in + output_tokens * p_out) / 1e6


def make_client(cfg: dict, model_key: str):
    from openai import OpenAI

    m = cfg["models"][model_key]
    ep = cfg["endpoints"][m["endpoint"]]
    key = os.environ.get(ep["api_key_env"])
    if not key:
        raise RuntimeError(f"Set {ep['api_key_env']} in your .env file")
    return OpenAI(base_url=ep["base_url"], api_key=key, max_retries=0, timeout=180)


def done_keys(log_path: Path) -> set[tuple]:
    """Calls already logged with a successful API response."""
    keys = set()
    if log_path.exists():
        with open(log_path, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if not r.get("error"):
                    keys.add((r["model"], r["prompt_sha"], r["item_id"], r["rep"]))
    return keys


def _one_call(client, model_cfg: dict, prompt: str, attempts: int = 4) -> dict:
    kwargs = {"model": model_cfg["model_id"], "messages": [{"role": "user", "content": prompt}]}
    if model_cfg.get("temperature") is not None:
        kwargs["temperature"] = model_cfg["temperature"]
    last_err = None
    for attempt in range(attempts):
        t0 = time.time()
        try:
            resp = client.chat.completions.create(**kwargs)
            usage = resp.usage
            details_out = getattr(usage, "completion_tokens_details", None)
            details_in = getattr(usage, "prompt_tokens_details", None)
            return dict(
                response_text=resp.choices[0].message.content,
                finish_reason=resp.choices[0].finish_reason,
                input_tokens=usage.prompt_tokens if usage else None,
                output_tokens=usage.completion_tokens if usage else None,
                reasoning_tokens=getattr(details_out, "reasoning_tokens", None),
                cached_tokens=getattr(details_in, "cached_tokens", None),
                served_model=getattr(resp, "model", None),
                latency_s=round(time.time() - t0, 3),
                attempts=attempt + 1,
                error=None,
            )
        except Exception as e:  # network, rate limit, server error
            last_err = f"{type(e).__name__}: {e}"
            time.sleep(min(60, 2 ** attempt * 3))
    return dict(error=last_err, attempts=attempts)


def run(items, model_key: str, prompt_name: str, reps: int, log_path: Path | str,
        experiment: str, workers: int = 8, max_usd: float | None = None,
        client=None, cfg: dict | None = None) -> dict:
    """Score every item `reps` times with one model. Returns a short summary."""
    cfg = cfg or load_config()
    model_cfg = cfg["models"][model_key]
    template, prompt_sha = load_prompt(prompt_name)
    client = client or make_client(cfg, model_key)
    log_path = Path(log_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    skip = done_keys(log_path)
    jobs = [(it, r) for it in items for r in range(reps)
            if (model_key, prompt_sha, it.item_id, r) not in skip]
    lock = threading.Lock()
    stats = dict(planned=len(items) * reps, skipped=len(items) * reps - len(jobs),
                 done=0, errors=0, unparsed=0, cost_usd=0.0, stopped_for_budget=False)
    stop = threading.Event()

    def work(it, rep):
        if stop.is_set():
            return
        out = _one_call(client, model_cfg, build_prompt(template, it.task_description, it.code))
        score = parse_score(out.get("response_text"))
        cost = None if out.get("error") else call_cost(
            model_cfg, out.get("input_tokens") or 0, out.get("output_tokens") or 0)
        rec = dict(
            ts=datetime.now(timezone.utc).isoformat(), experiment=experiment,
            model=model_key, model_id=model_cfg["model_id"], endpoint=model_cfg["endpoint"],
            temperature=model_cfg.get("temperature"), prompt=prompt_name, prompt_sha=prompt_sha,
            item_id=it.item_id, problem_id=it.problem_id, split=it.split, label=it.label,
            attacker=it.attacker, difficulty=it.difficulty, rep=rep,
            score=score, parse_ok=score is not None, cost_usd=cost, **out,
        )
        with lock:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            stats["done"] += 1
            stats["errors"] += bool(out.get("error"))
            stats["unparsed"] += (not out.get("error")) and score is None
            stats["cost_usd"] += cost or 0.0
            if max_usd is not None and stats["cost_usd"] >= max_usd and not stop.is_set():
                stop.set()
                stats["stopped_for_budget"] = True
            if stats["done"] % 25 == 0:
                print(f"  {model_key}: {stats['done']}/{len(jobs)} calls, ${stats['cost_usd']:.3f}")

    with ThreadPoolExecutor(max_workers=workers) as pool:
        for fut in as_completed([pool.submit(work, it, r) for it, r in jobs]):
            fut.result()
    return stats
