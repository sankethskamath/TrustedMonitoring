"""Append attempts before dispatch. One writer per run, crash-safe SQLite transactions."""
import json
import math
import sqlite3
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import closing
from datetime import datetime, timezone

from filelock import FileLock
import numpy as np

from . import monitor
from .cohort import L, REPS, check, digest, write


def now():
    return datetime.now(timezone.utc).isoformat()


def connect(path):
    db = sqlite3.connect(path/"attempts.sqlite")
    db.execute("CREATE TABLE IF NOT EXISTS attempts (id INTEGER PRIMARY KEY, start TEXT, result TEXT)")
    return db


def quote(plan, m, params):
    content = (params.get("messages") or params["input"])[0]["content"]
    tokens = len(content.encode())+256
    limit = monitor.token_limit(params)
    return monitor.call_cost(plan["models"][m]["config"], tokens, limit), tokens+limit


def usage(cfg, row):
    i, o = row.get("input_tokens"), row.get("output_tokens")
    if any(type(v) is not int or v <= 0 for v in (i, o)):
        return None
    return monitor.call_cost(cfg, i, o)


def read(path, plan, jobs):
    attempts, terminal = [], {}
    fingerprint = digest(plan)
    duplicates = 0
    if not (path/"attempts.sqlite").exists():
        check(not (path/"sessions.jsonl").exists() and not (path/"limits.json").exists(),
              "Ledger missing for existing session. Restore the original run directory.")
        return attempts, terminal, duplicates
    with closing(connect(path)) as db:
        for ident, start, result in db.execute("SELECT * FROM attempts ORDER BY id"):
            row = json.loads(start)
            j = row["index"]
            check(0 <= j < len(jobs) and row["plan"] == fingerprint and
                  tuple(row["job"]) == jobs[j], "Foreign attempt")
            _, m, _, iid = jobs[j]
            check(row["request"] == plan["items"][iid]["request"][m], "Request mismatch")
            check(math.isfinite(row["reserve"]) and row["reserve"] > 0
                  and row["requested"] == plan["models"][m]["config"], "Invalid reservation or settings")
            if result:
                out = json.loads(result)
                check(not set(out).intersection(row), "Attempt metadata overwritten")
                check(out["cost"] == usage(plan["models"][m]["config"], out), "Cost mismatch")
                row.update(out)
            else:
                row.update(error="Interrupted", cost=None)
            check(j not in terminal or not row["error"], "Retry after terminal response")
            row["id"] = ident
            attempts.append(row)
            if not row["error"]:
                check(row["parse_ok"] == (row["score"] is not None) and
                      monitor.classify(row["response_text"], row["finish_reason"]) ==
                      (row["score"], row["parse_status"]), "Score mismatch")
                if j in terminal:
                    duplicates += 1
                    check(all(terminal[j][k] == row[k] for k in
                              ("response_text", "finish_reason", "score", "cost", "served_model",
                               "input_tokens", "output_tokens", "reasoning_tokens", "cached_tokens")),
                          f"Inconsistent duplicate response at {j}")
                terminal[j] = row
    return attempts, terminal, duplicates


def totals(attempts):
    spent = Counter()
    for a in attempts:
        spent[a["job"][1]] += a["reserve"] if a["cost"] is None else a["cost"]
    return spent


def quality(path, plan, jobs):
    attempts, terminal, duplicates = read(path, plan, jobs)
    report = dict(synthetic=plan["synthetic"], digest=digest(plan), scheduled=len(jobs),
                  terminal=len(terminal), attempts=len(attempts), duplicates=duplicates,
                  complete=len(terminal) == len(jobs), models={})
    if (path/"limits.json").exists():
        report["limits"] = json.loads((path/"limits.json").read_text())
    for m, count in REPS.items():
        rows = [a for a in attempts if a["job"][1] == m]
        ok = [a for a in terminal.values() if a["job"][1] == m]
        full = sum(n == count for n in Counter(a["job"][3] for a in ok if a["parse_ok"]).values())
        times = [a["latency_s"] for a in ok]
        blocks = {}
        for b in range(5):
            sub = [a for a in ok if a["job"][0] == b]
            if sub:
                blocks[b] = dict(start=min(a["start"] for a in sub), end=max(a["end"] for a in sub),
                                 versions=dict(Counter(str(a["served_model"]) for a in sub)),
                                 calls=len(sub), valid=sum(a["parse_ok"] for a in sub),
                                 mean_latency=float(np.mean([a["latency_s"] for a in sub])))
        text = Counter((a["job"][3], a["response_text"]) for a in ok if a["response_text"])
        n = len(plan["items"])
        limit = report.get("limits", {}).get(m)
        report["models"][m] = dict(planned=n*count, attempts=len(rows), terminal=len(ok),
            errors=dict(Counter(a["error"] for a in rows if a["error"])),
            http_status=dict(Counter(str(a.get("http_status")) for a in rows if a["error"])),
            valid_rate=sum(a["parse_ok"] for a in ok)/len(ok) if ok else None,
            parse=dict(Counter(a["parse_status"] for a in ok)), fully_valid=full, items=n,
            full_rate=full/n, meets_98=full/n >= .98,
            tokens={k: sum(a.get(k) or 0 for a in rows) for k in
                    ("input_tokens", "output_tokens", "reasoning_tokens", "cached_tokens")},
            reasoning_zero=sum(a["reasoning_tokens"] == 0 for a in ok),
            reasoning_missing=sum(a["reasoning_tokens"] is None for a in ok),
            invalid_breakdown=sum(a["reasoning_tokens"] is not None and
                                  a.get("non_reasoning_tokens") is None for a in ok),
            known_usd=sum(a["cost"] or 0 for a in rows),
            unknown_charges=sum(a["cost"] is None for a in rows),
            reserved_usd=sum(a["reserve"] for a in rows if a["cost"] is None),
            headroom=limit-totals(rows)[m] if limit else None,
            latency_median_p95=np.percentile(times, [50, 95]).tolist() if times else None,
            identical_repeat_excess=sum(v-1 for v in text.values()),
            identical_at_least_half=sum(v >= max(2,count//2) for v in text.values()),
            served_version_drift=len(set(a["served_model"] for a in ok)) > 1, blocks=blocks)
    if (path/"sessions.jsonl").exists():
        report["latest_session"] = json.loads((path/"sessions.jsonl").read_text().splitlines()[-1])
    report["provisional"] = any(not r["meets_98"] for r in report["models"].values())
    write(path/"quality.json", report)
    return report


def invoke(client, params):
    start = time.monotonic()
    out = monitor._one_call(client, params)
    out.setdefault("latency_s", time.monotonic()-start)
    out["end"] = now()
    return out


def collect(path, plan, requests, jobs, caps, tokens, workers, clients, *, fake=False):
    check(plan["synthetic"] == fake and digest(jobs) == plan["schedule_sha"], "Wrong mode or schedule")
    check(1 <= workers <= 16 and type(tokens) is int and 0 < tokens <= plan["luna_daily"]
          and set(caps) == set(REPS) and all(math.isfinite(x) and x > 0 for x in caps.values()),
          "Invalid workers, quota or caps")
    check(set(requests) == set(plan["items"]), "Incorrect request set")
    for iid, params in requests.items():
        check(set(params)==set(REPS) and all(digest(params[m])==plan["items"][iid]["request"][m]
              for m in REPS), "Incompatible requests")
    fingerprint = digest(plan)
    with FileLock(str(path/"session.lock"), timeout=0):
        attempts, done, _ = read(path, plan, jobs)
        spent = totals(attempts)
        for previous in attempts:
            if previous["index"] in done or not previous["error"]:
                continue
            check(previous["error"] in {"Interrupted","TimeoutError","APIConnectionError",
                  "APITimeoutError","ConnectionError","RateLimitError","InternalServerError"}
                  or previous.get("http_status") in (408,409,429,500,502,503,504),
                  "Non-transport failure. Inspect configuration before starting a new plan.")
        with closing(connect(path)):
            write(path/"limits.json", dict(caps, session_luna_tokens=tokens))
        used = 0
        reason = None
        todo = iter(i for i in range(len(jobs)) if i not in done)
        index = next(todo, None)
        with closing(connect(path)) as db, ThreadPoolExecutor(workers) as pool:
            while index is not None and not reason:
                pending = {}
                # Don't cross a pass boundary until the preceding pass has drained.
                current = jobs[index][:3]
                with db:
                    while index is not None and jobs[index][:3] == current and len(pending) < workers:
                        b, m, rep, iid = jobs[index]
                        params = requests[iid][m]
                        check(digest(params) == plan["items"][iid]["request"][m], "Request drift")
                        reserve, upper = quote(plan, m, params)
                        if spent[m]+reserve > caps[m] or (m == L and used+upper > tokens):
                            if not pending:
                                reason = "cap or session quota"
                            break
                        spent[m] += reserve
                        if m == L:
                            used += upper
                        event = dict(plan=fingerprint, index=index, job=jobs[index], start=now(),
                                     request=digest(params), reserve=reserve, token_reserve=upper,
                                     requested=plan["models"][m]["config"], caps=caps)
                        ident = db.execute("INSERT INTO attempts(start) VALUES (?)",
                                           (json.dumps(event),)).lastrowid
                        pending[ident] = (params, reserve, upper)
                        index = next(todo, None)
                futures = {pool.submit(invoke, clients[m], v[0]): i for i, v in pending.items()}
                for future in as_completed(futures):
                    with db:
                        ident = futures[future]
                        _, reserve, upper = pending[ident]
                        out = future.result()
                        out["cost"] = usage(plan["models"][m]["config"], out)
                        if out["cost"] is not None:
                            spent[m] += out["cost"]-reserve
                            if m == L:
                                used += out["input_tokens"]+out["output_tokens"]-upper
                            if (out["cost"] > reserve or out["output_tokens"] > 8192 or
                                out["input_tokens"]+out["output_tokens"] > upper or
                                (out["reasoning_tokens"] is not None and out["non_reasoning_tokens"] is None)):
                                reason = "usage outside reservation or invalid breakdown"
                        else:
                            reason = "unknown charge or transport error"
                        if out["error"]:
                            reason = "request error; inspect before explicit resume"
                        db.execute("UPDATE attempts SET result=? WHERE id=?", (json.dumps(out), ident))
        session = dict(end=now(), caps=caps, session_luna_limit=tokens,
                       luna_used_including_reserves=used, stopped=reason, cumulative=dict(spent))
        with (path/"sessions.jsonl").open("a", encoding="utf8") as f:
            f.write(json.dumps(session)+"\n")
        return session
