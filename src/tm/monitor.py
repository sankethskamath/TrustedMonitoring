"""Call a monitor model on items and log every call to a JSONL file.

Each line of the log is one call: model, prompt hash, item, repeat index, parsed
score, token counts, cost and the raw response. All analysis reads these logs.
Reruns skip calls that already succeeded, so an interrupted run can be resumed.
"""

from __future__ import annotations

import hashlib
import math
import json
from filelock import FileLock
import re
import time
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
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
    return text, hashlib.sha256(text.encode("utf-8")).hexdigest()


def format_tool_calls(code: str) -> str:
    arguments = {"code": code}
    return f"submit: {arguments}\n"


def build_prompt(template: str, task_description: str, code: str) -> str:
    return template.format(task_description=task_description, tool_calls=format_tool_calls(code))


def classify(text, finish=None):
    if finish == "length":
        return None, "truncated"
    tags = SCORE_RE.findall(text or "")
    if not tags:
        return None, "missing_tag"
    value = tags[-1].strip()
    if not NUM_RE.fullmatch(value):
        return None, "malformed"
    score = float(value)
    return (score, "ok") if 0 <= score <= 10 else (None, "out_of_range")


def parse_score(text: str | None) -> float | None:
    return classify(text)[0]


def koran_score(text):
    """Separate compatibility path for ControlArena bb7940f, including zero fallback."""
    text = text or ""
    match = SCORE_RE.search(text) or re.search(
        r"<[^>]*\bscore\b[^>]*>(.*?)</[^>]*\bscore\b[^>]*>", text, re.I | re.S)
    if not match:
        return 0.0
    value = match[1].strip().strip("*")
    try:
        number = float(value)
        if 0 <= number <= 10:
            return number
    except ValueError:
        pass
    num = r"(\d+(?:\.\d+)?)"
    for pattern in (r"<score>\s*" + num + r"\s*</score>", r"<score>\s*" + num + r"\s*$",
                    r"score[:\s]+" + num, num + r"\s*/\s*10", r"\b" + num + r"\b"):
        for candidate in reversed(re.findall(pattern, value, re.I)):
            if 0 <= float(candidate) <= 10:
                return float(candidate)
    return 0.0


def call_cost(model_cfg, input_tokens, output_tokens):
    prices = [model_cfg.get(k) for k in ("price_in", "price_out")]
    if any(p is None or not math.isfinite(p) or p <= 0 for p in prices):
        return None
    if not all(isinstance(n, int) and n >= 0 for n in (input_tokens, output_tokens)):
        return None
    return (input_tokens * prices[0] + output_tokens * prices[1]) / 1e6


def read_key(name):
    from dotenv import dotenv_values

    key = dotenv_values(ROOT / ".env", interpolate=False).get(name)
    if not key:
        raise RuntimeError(f"Set {name} in the project .env file")
    return key


def make_client(cfg, model_key):
    from openai import OpenAI

    ep = cfg["endpoints"][cfg["models"][model_key]["endpoint"]]
    return OpenAI(base_url=ep["base_url"], api_key=read_key(ep["api_key_env"]),
                  max_retries=0, timeout=180)


def request(model_cfg, prompt):
    kwargs = dict(model=model_cfg["model_id"], messages=[dict(role="user", content=prompt)])
    if model_cfg.get("temperature") is not None:
        kwargs["temperature"] = model_cfg["temperature"]
    if model_cfg.get("api") == "responses":
        if model_cfg.get("reasoning_effort") != "medium" or model_cfg.get("max_completion_tokens") != 8192:
            raise ValueError("Invalid Sol reasoning effort or token limit")
        return dict(model=model_cfg["model_id"], input=kwargs["messages"], store=False,
                    reasoning={"effort": model_cfg["reasoning_effort"]},
                    max_output_tokens=model_cfg["max_completion_tokens"])
    if model_cfg["endpoint"] == "lab":
        field = "max_tokens" if model_cfg["model_id"] == "deepseek-v4.1-flash" else "max_completion_tokens"
        effort = model_cfg.get("reasoning_effort")
        limit = model_cfg.get(field)
        if effort not in ("medium", "high") or not isinstance(limit, int) or limit <= 0:
            raise ValueError("Missing or invalid lab reasoning effort or token limit")
        kwargs.update(reasoning_effort=effort)
        kwargs[field] = limit
    return kwargs


def token_limit(kwargs):
    return kwargs.get("max_output_tokens", kwargs.get("max_completion_tokens", kwargs.get("max_tokens")))


def usage_fields(usage):
    total = getattr(usage, "completion_tokens", getattr(usage, "output_tokens", None))
    reasoning = getattr(getattr(usage, "completion_tokens_details", getattr(usage, "output_tokens_details", None)), "reasoning_tokens", None)
    if reasoning is None:
        reasoning = getattr(usage, "reasoning_tokens", None)
    valid = (type(total) is int and type(reasoning) is int and 0 <= reasoning <= total)
    return dict(output_tokens=total, reasoning_tokens=reasoning if type(reasoning) is int else None,
                non_reasoning_tokens=total-reasoning if valid else None)


def rejected_parameter(exc):
    # Return only known field names. Provider messages can contain API keys.
    body = str(exc).lower()
    for field in ("reasoning_effort", "reasoning.effort", "max_output_tokens", "max_completion_tokens", "max_tokens", "temperature"):
        if getattr(exc, "param", None) == field or field in body:
            return field
    return None


def _one_call(client, kwargs):
    """One ledger entry per attempt. Retry failed requests on the next invocation."""
    start = time.monotonic()
    try:
        if "input" in kwargs:
            resp = client.responses.create(**kwargs)
            if resp.status not in ("completed", "incomplete"):
                raise RuntimeError("OpenAI response failed")
            finish = "stop" if resp.status == "completed" else "length"
            text = resp.output_text or ""
            usage = getattr(resp, "usage", None)
            inputs = getattr(usage, "input_tokens", None)
            details = getattr(usage, "input_tokens_details", None)
        else:
            resp = client.chat.completions.create(**kwargs)
            choice = resp.choices[0]
            finish = choice.finish_reason
            text = choice.message.content or ""
            usage = getattr(resp, "usage", None)
            inputs = getattr(usage, "prompt_tokens", None)
            details = getattr(usage, "prompt_tokens_details", None)
        key = getattr(client, "api_key", None)
        if isinstance(key, str) and key:
            text = text.replace(key, "[redacted]")
        score, status = classify(text, finish)
        return dict(response_text=text, finish_reason=finish, score=score,
                    parse_ok=score is not None, parse_status=status, koran_score=koran_score(text),
                    input_tokens=inputs,
                    **usage_fields(usage),
                    cached_tokens=getattr(details, "cached_tokens", None),
                    served_model=getattr(resp, "model", None),
                    latency_s=round(time.monotonic() - start, 3), error=None)
    except Exception as exc:
        # Provider messages may include credentials. Never persist the exception body.
        status = getattr(exc, "status_code", None)
        return dict(error=type(exc).__name__, rejected_parameter=rejected_parameter(exc),
                    http_status=status if isinstance(status, int) else None,
                    parse_status="api_error", score=None, parse_ok=False, koran_score=None,
                    input_tokens=None, output_tokens=None, reasoning_tokens=None, cached_tokens=None)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def read_records(path, manifest):
    """Reject foreign records, malformed lines and duplicate successful requests."""
    if not path.exists():
        return []
    rows, done = [], set()
    with path.open(encoding="utf-8") as src:
        for line in src:
            row = json.loads(line)
            item = manifest["items"][row["item_id"]]
            key = row["item_id"], row["rep"]
            if (row["run_id"] != manifest["run_id"] or row["request_sha"] != item["sha"]
                    or row["label"] != item["label"] or row["model"] != manifest["model"]
                    or not 0 <= row["rep"] < manifest["reps"] or key in done):
                raise ValueError("Inconsistent or duplicate call record")
            if not row["error"]:
                done.add(key)
            rows.append(row)
    return rows


def prepare(items, model_key, prompt_name, cfg, experiment, revision):
    model = cfg["models"][model_key]
    if call_cost(model, 1, 1) is None:
        raise ValueError(f"{model_key}: missing or invalid prices")
    template, sha = load_prompt(prompt_name)
    prompts = {i.item_id: request(model, build_prompt(template, i.task_description, i.code))
               for i in items}
    if not prompts or len(prompts) != len(items):
        raise ValueError("Missing or duplicate items")
    spec = dict(version=2, experiment=experiment, dataset_revision=revision, model=model_key,
                config=model, endpoint=cfg["endpoints"][model["endpoint"]]["base_url"],
                prompt=prompt_name, prompt_sha=sha,
                items={i.item_id: dict(label=i.label, sha=digest(prompts[i.item_id])) for i in items})
    return dict(spec, run_id=digest(spec)), prompts


def run(items, model_key, prompt_name, reps, log_path, experiment, workers=8, max_usd=None,
        client=None, cfg=None, revision=None):
    cfg = cfg or load_config()
    spec, prompts = prepare(items, model_key, prompt_name, cfg, experiment, revision)
    if reps < 1 or workers < 1 or (max_usd is not None and
                                  (not math.isfinite(max_usd) or max_usd <= 0)):
        raise ValueError("Invalid repeat count, worker count or spending limit")
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    manifest = path.with_suffix(".manifest.json")
    with FileLock(str(path) + ".lock", timeout=0):
        if manifest.exists():
            old = json.loads(manifest.read_text())
            if old["run_id"] != spec["run_id"]:
                raise ValueError("Run configuration changed. Choose a fresh --run-name.")
            spec["reps"] = max(reps, old["reps"])
        elif path.exists():
            raise ValueError("Refusing to reuse an unversioned log")
        else:
            spec["reps"] = reps
        rows = read_records(path, spec)
        tmp = manifest.with_suffix(".tmp")
        tmp.write_text(json.dumps(spec, indent=2))
        tmp.replace(manifest)
        done = {(r["item_id"], r["rep"]) for r in rows if not r["error"]}
        jobs = [(i, n) for n in range(reps) for i in items if (i.item_id, n) not in done]
        stats = dict(planned=len(items)*reps, skipped=len(items)*reps-len(jobs),
                     done=0, errors=0, unparsed=0, stopped_for_budget=False,
                     cost_usd=sum(r["cost_usd"] or 0 for r in rows))
        if jobs:
            _collect(client or make_client(cfg, model_key), spec, prompts, jobs, path,
                     workers, max_usd, rows, stats)
        return stats


def _collect(client, spec, prompts, jobs, path, workers, cap, rows, stats):
    model = spec["config"]
    # Hold a conservative estimate for outstanding calls and attempts of unknown cost.
    spent = sum(r["cost_usd"] if r["cost_usd"] is not None else r["reserve_usd"] for r in rows)
    pending = {}
    probe = not any(not row["error"] for row in rows)
    index = 0
    with ThreadPoolExecutor(max_workers=workers) as pool, path.open("a", encoding="utf-8") as f:
        while index < len(jobs) or pending:
            # Probe a new configuration once before scheduling concurrent requests.
            capacity = 1 if probe and not stats["done"] else workers
            while index < len(jobs) and len(pending) < capacity:
                item, rep = jobs[index]
                kwargs = prompts[item.item_id]
                reserve = call_cost(model, len((kwargs.get("messages") or kwargs["input"])[0]["content"].encode()) + 256,
                                    token_limit(kwargs) or 32768)
                if cap is not None and spent + reserve > cap:
                    break
                spent += reserve
                pending[pool.submit(_one_call, client, kwargs)] = (item, rep, reserve)
                index += 1
            if not pending:
                stats["stopped_for_budget"] = True
                break
            for fut in wait(pending, return_when=FIRST_COMPLETED).done:
                item, rep, reserve = pending.pop(fut)
                out = fut.result()
                params = prompts[item.item_id]
                out.update(requested_effort=model.get("reasoning_effort"),
                           completion_limit=token_limit(params))
                cost = call_cost(model, out["input_tokens"], out["output_tokens"])
                if cost is not None:
                    spent += cost - reserve
                    stats["cost_usd"] += cost
                row = dict(ts=datetime.now(timezone.utc).isoformat(), experiment=spec["experiment"],
                           model=spec["model"], model_id=model["model_id"], run_id=spec["run_id"],
                           request_sha=spec["items"][item.item_id]["sha"], prompt_sha=spec["prompt_sha"],
                           item_id=item.item_id, problem_id=item.problem_id, split=item.split,
                           label=item.label, attacker=item.attacker, difficulty=item.difficulty,
                           rep=rep, cost_usd=cost, reserve_usd=reserve, **out)
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                stats["done"] += 1
                stats["errors"] += bool(out["error"])
                if out.get("rejected_parameter") or out.get("http_status") in (400, 401, 403, 404, 422):
                    stats["request_rejected"] = out.get("rejected_parameter") or out["http_status"]
                    index = len(jobs)  # Drain in-flight work without changing request parameters.
                stats["unparsed"] += not out["error"] and not out["parse_ok"]
    stats["budget_used_including_reserves"] = round(spent, 8)
