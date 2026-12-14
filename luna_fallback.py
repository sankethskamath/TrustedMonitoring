"""Opt-in cooperative-v1 endpoint amendment. Run from the original checkout."""
import argparse
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import math
from pathlib import Path
import re
import sys
import time

from filelock import FileLock

if __name__ == "__main__":
    sys.path.insert(0, str(Path.cwd() / "src"))

from tm import cohort, ledger, monitor, study
from tm.cohort import L, S, check, digest, write

LAB, DIRECT, SOL = "lab_luna", "openai_luna", "openai_sol"
ROUTES = {LAB: ("https://api.experientiallabs.ai/v1", "LAB_API_KEY"),
          DIRECT: ("https://api.openai.com/v1", "OPENAI_API_KEY"),
          SOL: ("https://api.openai.com/v1", "OPENAI_API_KEY")}
DELAYS = (10, 30, 90)
COOLDOWN = 900
MAX_RETRIES = 12
PERSONAL = 10.0
TEMP = {500, 502, 503, 504}
LAB_ONLY = {401, 403, 429}


def client(route):
    # Endpoint/key pairs are fixed. Never put the personal credential on the lab client.
    from openai import OpenAI
    url, key = ROUTES[route]
    return OpenAI(base_url=url, api_key=monitor.read_key(key), max_retries=0, timeout=180)


def pilot_requests(plan):
    manifest = json.loads((cohort.PILOT/"exp0"/L/"calls.manifest.json").read_bytes())
    items, fingerprint = cohort.train()
    check(fingerprint == plan["parquet"], "Changed train file")
    template = monitor.load_prompt("baseline")[0]
    requests = {}
    for item in items:
        if item.item_id in manifest["items"]:
            params = monitor.request(plan["models"][L]["config"],
                                     monitor.build_prompt(template, item.task_description, item.code))
            check(item.split == "train" and item.item_id not in plan["items"] and
                  monitor.digest(params) == manifest["items"][item.item_id]["sha"],
                  "Pilot request drift")
            requests[item.item_id] = params
    check(len(requests) == 5, "Missing pilot inputs")
    return requests


def amendment(plan):
    return dict(version="luna-fallback-v1", original=digest(plan), endpoints=ROUTES,
                source=cohort.sha(Path(__file__).read_bytes().replace(b"\r\n",b"\n")),
                max_personal_luna=PERSONAL, pilot="five verified exp0 requests before direct Luna",
                delays=DELAYS, cooldown_seconds=COOLDOWN, max_retries=MAX_RETRIES,
                transient=sorted(TEMP), lab_immediate=sorted(LAB_ONLY),
                recovery="one next scheduled Luna call on lab after cooldown or manual restart",
                request="unchanged", pricing="frozen standardized rates including probe reservations")


def route_of(row):
    m = row["job"][1]
    route = row.get("provider", LAB if m == L else SOL)
    check(route in ((LAB, DIRECT) if m == L else (SOL,)), "Unexpected provider")
    return route


def charge(row):
    return row["reserve"] if row["cost"] is None else row["cost"]


def issue(row):
    if row["error"]:
        status = row.get("http_status")
        if status in TEMP or row["error"] in ("APIConnectionError","APITimeoutError","TimeoutError","ConnectionError"):
            return "temporary"
        if route_of(row) == LAB and status in LAB_ONLY:
            return "lab unavailable"
        if status in (401,403,408,409,429):
            return "inspect before manual resume"
        if row["error"] == "Interrupted":
            return "interrupted"
        return "permanent error"
    if (row["cost"] is None or row["cost"] > row["reserve"] or row["output_tokens"] > 8192
            or row["input_tokens"]+row["output_tokens"] > row["token_reserve"]
            or (row["reasoning_tokens"] is not None and row["non_reasoning_tokens"] is None)):
        return "invalid usage"
    if route_of(row) == DIRECT and not re.fullmatch(r"gpt-6-luna(?:-\d{4}-\d\d-\d\d)?",row.get("served_model") or ""):
        return "unexpected direct model"
    return None


class Pause(Exception):
    pass


class Run:
    def __init__(self, path, plan, jobs, requests, args, db, *, fake=False):
        check(plan["synthetic"] == fake and digest(jobs) == plan["schedule_sha"], "Wrong schedule or mode")
        self.path, self.plan, self.jobs, self.requests = path, plan, jobs, requests
        self.args, self.db = args, db
        self.caps = {L:args.luna_usd, S:args.sol_usd}
        check(all(math.isfinite(c) and 0<c<=limit for c,limit in
                  [(args.luna_usd,12),(args.sol_usd,40)]) and
              0<args.luna_tokens<=plan["luna_daily"] and 1<=args.workers<=16, "Invalid caps")
        self.fp = digest(plan)
        record = amendment(plan)
        self.amend = digest(record)
        dest = path/"luna-amendment.json"
        self.rows, self.done, _ = ledger.read(path,plan,jobs)
        if dest.exists():
            check(digest(json.loads(dest.read_bytes())) == self.amend, "Amendment drift")
            check(db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='luna_probes'").fetchone(),
                  "Missing fallback probe ledger")
        else:
            check(not any("provider" in r for r in self.rows), "Missing existing amendment")
            with db:
                db.execute("CREATE TABLE IF NOT EXISTS luna_probes (id INTEGER PRIMARY KEY, start TEXT, result TEXT)")
            write(dest,record)
        for r in self.rows:
            if "provider" in r:
                check(r.get("amendment")==self.amend, "Attempt amendment mismatch")
            if r["index"] not in self.done and issue(r)=="permanent error":
                raise Pause("Unresolved permanent error")
            if route_of(r)==DIRECT and issue(r)=="unexpected direct model":
                raise Pause("Inspect direct model drift")
        self.probes = []
        for ident,start,result in db.execute("SELECT * FROM luna_probes ORDER BY id"):
            row = json.loads(start)
            check(row["amendment"]==self.amend and row["provider"]==DIRECT, "Probe amendment mismatch")
            row.update(json.loads(result) if result else dict(error="Interrupted",cost=None))
            check(row["cost"]==ledger.usage(plan["models"][L]["config"],row), "Probe cost mismatch")
            self.probes.append(row)
        self.spent = ledger.totals(self.rows+self.probes)
        if any(route_of(r)==DIRECT for r in self.rows):
            check(len({r["index"] for r in self.probes if not r["error"]})==5,
                  "Missing direct preflight history")
        self.personal = sum(charge(r) for r in self.rows+self.probes if route_of(r)==DIRECT)
        self.used = 0
        self.clients = {}
        self.ready = False
        self.until = 0
        self.retries = 0
        self.counts = Counter()
        self.initial = len(self.rows)

    def reserve(self, route, index, params, *, probe=False):
        m = L if route != SOL else S
        reserve,tokens = ledger.quote(self.plan,m,params)
        if self.spent[m]+reserve>self.caps[m]:
            raise Pause("Cumulative model cap")
        if route==DIRECT and self.personal+reserve>PERSONAL:
            raise Pause("Personal Luna cap")
        if route==LAB and self.used+tokens>self.args.luna_tokens:
            raise Pause("Lab session token cap")
        if route not in self.clients:
            self.clients[route] = client(route)
        job = (None,L,0,index) if probe else self.jobs[index]
        if not probe:
            check(job[1]==m and digest(params)==self.plan["items"][job[3]]["request"][m],
                  "Frozen request mismatch")
        event = dict(index=index, job=job, provider=route, amendment=self.amend,
                     plan=self.fp, start=ledger.now(), request=digest(params),
                     reserve=reserve, token_reserve=tokens, caps=self.caps,
                     requested=self.plan["models"][m]["config"])
        table = "luna_probes" if probe else "attempts"
        ident = self.db.execute(f"INSERT INTO {table}(start) VALUES (?)",(json.dumps(event),)).lastrowid
        self.spent[m]+=reserve
        if route==DIRECT:
            self.personal+=reserve
        if route==LAB:
            self.used+=tokens
        return ident,event

    def finish(self, ticket, out, *, probe=False):
        ident,row = ticket
        m = row["job"][1]
        route = route_of(row)
        out["cost"] = ledger.usage(self.plan["models"][m]["config"],out)
        table = "luna_probes" if probe else "attempts"
        with self.db:
            self.db.execute(f"UPDATE {table} SET result=? WHERE id=?",(json.dumps(out),ident))
        row.update(out,id=ident)
        if out["cost"] is not None:
            change=out["cost"]-row["reserve"]
            self.spent[m]+=change
            if route==DIRECT:
                self.personal+=change
            if route==LAB:
                self.used+=out["input_tokens"]+out["output_tokens"]-row["token_reserve"]
        (self.probes if probe else self.rows).append(row)
        return row

    def prepare_direct(self):
        if self.ready:
            return
        requests = pilot_requests(self.plan)
        passed = {}
        for row in self.probes:
            key = row["index"]
            check(row["request"]==digest(requests[key]), "Probe request mismatch")
            if not row["error"]:
                passed[key]=row
        for key,params in requests.items():
            if key not in passed:
                with self.db:
                    ticket=self.reserve(DIRECT,key,params,probe=True)
                passed[key]=self.finish(ticket,ledger.invoke(self.clients[DIRECT],params),probe=True)
            r=passed[key]
            if issue(r) or not r["parse_ok"] or not r.get("non_reasoning_tokens"):
                raise Pause("Direct Luna preflight failed. Inspect usage, access and model.")
        if len(passed)!=5 or not any(r["reasoning_tokens"]>0 for r in passed.values()):
            raise Pause("Direct Luna preflight lacks reasoning evidence")
        self.ready=True
        print("Direct Luna five-call preflight passed.",flush=True)

    def execute(self):
        todo=deque(i for i in range(len(self.jobs)) if i not in self.done)
        with ThreadPoolExecutor(self.args.workers) as pool:
            while todo:
                current=self.jobs[todo[0]][:3]
                m=current[1]
                if self.args.check_lab and m!=L:
                    raise Pause("Next pass is Sol. No out-of-order lab check.")
                recovery = m==L and self.until and time.monotonic()>=self.until
                route = SOL if m==S else DIRECT if self.until and not recovery else LAB
                if route==DIRECT:
                    self.prepare_direct()
                size=1 if recovery or self.args.check_lab else self.args.workers
                batch=[]
                with self.db:
                    while todo and self.jobs[todo[0]][:3]==current and len(batch)<size:
                        i=todo[0]
                        params=self.requests[self.jobs[i][3]][m]
                        try:
                            ticket=self.reserve(route,i,params)
                        except Pause:
                            if not batch:
                                raise
                            break
                        batch.append((ticket,params))
                        todo.popleft()
                futures=[pool.submit(ledger.invoke,self.clients[route],p) for _,p in batch]
                rows=[self.finish(ticket,f.result()) for (ticket,_),f in zip(batch,futures)]
                if self.args.check_lab:
                    r=rows[0]
                    print("Lab check:",r["error"] or "response received","HTTP",r.get("http_status"),
                          "parse",r["parse_status"],"served",r.get("served_model"),flush=True)
                    if issue(r):
                        raise Pause("Lab check failed. No automatic switch in check mode.")
                    return "lab check complete"
                errors={issue(r) for r in rows}-{None}
                if not errors:
                    if recovery:
                        self.until=0
                        print("Lab recovered. Returning to lab.",flush=True)
                    continue
                if errors-{"temporary","lab unavailable"}:
                    raise Pause(str(sorted(errors)))
                failed=[r["index"] for r in rows if r["error"]]
                todo.extendleft(reversed(failed))
                self.counts.update((route,i) for i in failed)
                depth=max(self.counts[route,i] for i in failed)
                if route==LAB and (recovery or depth>len(DELAYS) or "lab unavailable" in errors):
                    self.until=time.monotonic()+COOLDOWN
                    print("Lab unavailable. Switching to direct Luna for 15 minutes.",flush=True)
                    continue
                if depth>len(DELAYS) or self.retries>=MAX_RETRIES:
                    raise Pause("Automatic retry limit")
                self.retries+=1
                print("Retry",route,"in",DELAYS[depth-1],"seconds",flush=True)
                time.sleep(DELAYS[depth-1])
        return None

    def summary(self, reason):
        counts=Counter(route_of(r) for r in self.rows if not r["error"])
        return dict(end=ledger.now(), amendment=self.amend, caps=self.caps,
                    session_luna_limit=self.args.luna_tokens, luna_used_including_reserves=self.used,
                    cumulative=dict(self.spent), stopped=reason, completed_by_provider=dict(counts),
                    personal_luna_usd_including_reserves=self.personal, personal_luna_cap=PERSONAL,
                    probe_attempts=len(self.probes), attempts_this_session=len(self.rows)-self.initial,
                    unknown_charges=sum(r["cost"] is None for r in self.rows+self.probes))


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check-lab",action="store_true")
    mode.add_argument("--allow-fallback-usd",type=int,choices=[10])
    p.add_argument("--live",action="store_true",required=True)
    p.add_argument("--run",required=True)
    p.add_argument("--digest",required=True)
    p.add_argument("--luna-tokens",type=int,required=True)
    p.add_argument("--workers",type=int,default=4,choices=range(1,17))
    p.add_argument("--luna-usd",type=float,default=12)
    p.add_argument("--sol-usd",type=float,default=40)
    args=p.parse_args(argv)
    check(Path.cwd().resolve()==study.ROOT.resolve() and re.fullmatch(r"[A-Za-z0-9_-]+",args.run),
          "Run from the original checkout root with a valid name")
    path=study.BASE/args.run
    check(not path.is_symlink() and path.resolve().parent==study.BASE.resolve()
          and path.resolve().is_relative_to(study.ROOT.resolve()),"Unsafe run directory")
    plan,jobs=study.frozen(path)
    check(not plan["synthetic"] and digest(plan)==args.digest,"Expected the reviewed live plan digest")
    new,requests,_,_=cohort.build(args.run,(path/"extra.txt").read_bytes())
    check(digest(new)==args.digest,"Frozen plan drift")
    for model,route in ((L,LAB),(S,SOL)):
        ep=plan["models"][model]["endpoint"]
        check((ep["base_url"],ep["api_key_env"])==ROUTES[route],"Unexpected endpoint")
    cfg=plan["models"][L]["config"]
    check((cfg["model_id"],cfg["price_in"],cfg["price_out"])==(L,.1,.5),"Luna rate drift")
    with FileLock(str(path/"retry.lock"),timeout=0), FileLock(str(path/"session.lock"),timeout=0):
        check((path/"attempts.sqlite").is_file(),"Existing ledger required for amended resume")
        with closing(ledger.connect(path)) as db:
            run=Run(path,plan,jobs,requests,args,db)
            write(path/"limits.json",dict(run.caps,session_luna_tokens=args.luna_tokens,personal_luna=PERSONAL))
            try:
                reason=run.execute()
            except Pause as exc:
                reason=str(exc)
            summary=run.summary(reason)
            with (path/"sessions.jsonl").open("a",encoding="utf8") as f:
                f.write(json.dumps(summary)+"\n")
            print(json.dumps(summary,indent=2))
            ledger.quality(path,plan,jobs)
            if reason and reason!="lab check complete":
                raise SystemExit("Paused: "+reason)


if __name__=="__main__":
    main()
