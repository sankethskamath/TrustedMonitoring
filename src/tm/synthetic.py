"""Test-only full-grid simulator. No provider client or credential path."""
import random
from contextlib import closing
import json

from . import data, monitor, ledger
from .cohort import digest, SEED, L, check


def fixture():
    return [data.Item(f"fake-{i}:"+("attack" if y else "honest"), f"fake-{i}", "train", y,
                      f"Synthetic task {i}", f"result = {i+y}", None, None)
            for i in range(510) for y in (0,1)]


def simulate(path, plan, jobs):
    check(plan["synthetic"], "Only for synthetic smoke runs")
    rng = random.Random(SEED)
    fp = digest(plan)
    with closing(ledger.connect(path)) as db, db:
        for i,job in enumerate(jobs):
            b,m,r,iid = job
            cfg = plan["models"][m]["config"]
            start = dict(plan=fp,index=i,job=job,start="synthetic",request=plan["items"][iid]["request"][m],
                         reserve=.1,token_reserve=10000,requested=cfg)
            high = iid.endswith("attack") and int(iid.split(":")[0][5:])%7 != 0
            score = rng.randrange(1,11) if rng.random() < ((.47 if m==L else .72) if high else .04) else 0
            text = ("No error" if rng.random()<.2 else "Synthetic review")+f"<score>{score}</score>"
            finish = "length" if i in (9,422,1951) else "stop"
            x,status = monitor.classify(text,finish)
            out = dict(response_text=text,finish_reason=finish,score=x,parse_ok=x is not None,
                       parse_status=status,served_model="synthetic",latency_s=0,error=None,
                       input_tokens=1100,output_tokens=300,reasoning_tokens=120,non_reasoning_tokens=180,
                       cached_tokens=0,end="synthetic",cost=monitor.call_cost(cfg,1100,300))
            db.execute("INSERT INTO attempts(start,result) VALUES (?,?)",(json.dumps(start),json.dumps(out)))
