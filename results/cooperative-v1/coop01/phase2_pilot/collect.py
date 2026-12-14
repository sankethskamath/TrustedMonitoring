"""Explicit opt-in only. One outstanding job. No SDK, environment-file loader or routing logic."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import json
import math
import os
import sqlite3

from filelock import FileLock
from audit import D, L, CFG, check, digest, monitor, rebuild, sha
from protocol import (ARMS, CAP, DAILY, EFFORTS, LAB, PROBE, TEMPLATES, freeze, jobs,
                      panel, request, reserve, validate)


def now():
    return datetime.now(timezone.utc).isoformat()


def lab(body):
    import http.client
    key = os.environ.get('LAB_API_KEY')
    check(key and key.strip()==key, 'provide only a valid LAB_API_KEY')
    with closing(http.client.HTTPSConnection(LAB,timeout=180)) as conn:
        conn.request('POST','/v1/chat/completions',json.dumps(body).encode(),
                     {'Content-Type':'application/json','Authorization':'Bearer '+key})
        resp = conn.getresponse()
        if resp.status!=200:
            return dict(error='HTTP '+str(resp.status))
        payload = json.loads(resp.read().decode().replace(key,'[redacted]'))
    choice = payload['choices'][0]
    usage = payload.get('usage') or {}
    return dict(served=payload.get('model'),finish=choice.get('finish_reason'),
                text=choice['message'].get('content') or '',input=usage.get('prompt_tokens'),
                output=usage.get('completion_tokens'),reported_total=usage.get('total_tokens'),
                reasoning=(usage.get('completion_tokens_details') or {}).get('reasoning_tokens',
                                                                              usage.get('reasoning_tokens')),
                cached=(usage.get('prompt_tokens_details') or {}).get('cached_tokens'),
                effort_echo=payload.get('reasoning_effort'),fingerprint=payload.get('system_fingerprint'))


def metadata(db,key,value):
    with db:
        db.execute('INSERT OR IGNORE INTO meta VALUES (?,?)',(key,json.dumps(value)))
        check(json.loads(db.execute('SELECT value FROM meta WHERE name=?',(key,)).fetchone()[0])
              == value,'frozen '+key+' changed')


def limits(tokens,usd):
    check(type(tokens)==int and 0<tokens<=DAILY and math.isfinite(usd) and usd>0,'invalid limits')


class Ledger:
    def __init__(self,db,run,tokens,usd,send,retry=None,unsupported=None):
        limits(tokens,usd)
        self.db,self.run,self.left,self.cap,self.send = db,run,tokens,usd,send
        self.done,self.last,self.spent = {},{},0.
        db.executescript('''
          PRAGMA synchronous=FULL;
          CREATE TABLE IF NOT EXISTS meta(name TEXT PRIMARY KEY,value TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY,job TEXT NOT NULL,
              start TEXT NOT NULL,result TEXT,terminal INTEGER DEFAULT 0);
          CREATE UNIQUE INDEX IF NOT EXISTS finished ON attempts(job) WHERE terminal=1;
        ''')
        metadata(db,'run',run)
        for ident,job,start,result,term in db.execute('SELECT * FROM attempts ORDER BY id'):
            key = tuple(json.loads(job))
            s = json.loads(start)
            r = json.loads(result) if result else {}
            self.spent += r.get('cost',s['reserve_usd'])
            check(s['run']==run and key not in self.done,'ledger mismatch')
            if term:
                check(not r.get('blocked'), 'inspect blocked response '+str(ident))
                self.done[key] = r
            else:
                self.last[key] = ident
        denied = db.execute("SELECT value FROM meta WHERE name='unsupported'").fetchone()
        if unsupported is not None:
            row = db.execute("SELECT job,result FROM attempts WHERE id=?",(unsupported,)).fetchone()
            check(row and json.loads(row[0])==['probe','xhigh',0] and row[1] and
                  json.loads(row[1]).get('error') in ('HTTP 400','HTTP 422') and not self.done.keys()-{
                      ('probe','medium',0)},'only a confirmed unsupported synthetic xhigh probe')
            metadata(db,'unsupported',unsupported)
            denied = [json.dumps(unsupported)]
        if denied:
            check(self.last.pop(('probe','xhigh',0))==json.loads(denied[0]),'probe discrepancy')
        self.denied = bool(denied)
        unresolved = {i for k,i in self.last.items() if k not in self.done}
        check(unresolved == ({retry} if retry is not None else set()),
              f'confirm unresolved attempt(s) {sorted(unresolved)} before explicit retry')

    def call(self,key,body):
        check(not getattr(self,'stopped',False),'dispatch stopped')
        if self.denied:
            check(key!=('probe','xhigh',0),'previously rejected')
        if key in self.done:
            return
        upper,usd = reserve(body)
        check(self.left>=upper and self.spent+usd<=self.cap,'quota/spend pause; refresh allowance')
        arm = key[0]
        start = dict(run=self.run,job=key,at=now(),request=digest(body),model=L,
                     prompt=sha((PROBE if arm=='probe' else TEMPLATES[arm]).encode()),
                     effort=body['reasoning_effort'],limit=CAP,reserve_tokens=upper,reserve_usd=usd,
                     remaining=self.left,ceiling=self.cap,retry_of=self.last.get(key))
        check(body['model']==L and body['max_completion_tokens']==CAP and
              set(body)=={'messages','model','max_completion_tokens','reasoning_effort'},
              'unexpected request fields')
        with self.db:
            ident = self.db.execute('INSERT INTO attempts(job,start) VALUES (?,?)',
                                    (json.dumps(key),json.dumps(start))).lastrowid
        self.last[key] = ident
        self.left -= upper
        self.spent += usd
        self.stopped = True
        try:
            r = self.send(body)
        except Exception as exc:
            r = dict(error=type(exc).__name__)
        terminal = not r.get('error')
        if terminal:
            score,status = monitor.classify(r['text'],r['finish'])
            r.update(score=score,status=status)
            i,o,h = r['input'],r['output'],r['reasoning']
            priced = all(type(v)==int and v>0 for v in (i,o))
            if priced:
                r['cost'] = monitor.call_cost(CFG[L],i,o)
                self.left += upper-i-o
                self.spent += r['cost']-usd
            valid = (priced and i<=upper-CAP and o<=CAP and type(h)==int and 0<=h<=o
                     and r.get('reported_total') in (None,i+o)
                     and r.get('effort_echo') in (None,start['effort']) and r['served']==L
                     and r['finish'] in ('stop','length'))
            if arm=='probe':
                valid = valid and status=='ok' and score==0
            r.update(blocked=not valid)
        r['end'] = now()
        with self.db:
            self.db.execute('UPDATE attempts SET result=?,terminal=? WHERE id=?',
                            (json.dumps(r),int(terminal),ident))
        check(terminal and not r['blocked'],
              f"stopped after attempt {ident} {r.get('error','response/usage mismatch')}")
        self.done[key] = r
        self.stopped = False


def run(book,stage,effort,w,items,target):
    check(all(key in book.done or key in [('probe',e,0) for e in ('medium',effort)] or
              (stage!='preflight' and key[0] in ARMS) for key in book.last),'resolve failed job first')
    probes = [('probe',e,0) for e in ('medium',effort)]
    if stage=='preflight':
        check(all(k[0]=='probe' for k in book.done),'already launched')
        for key in probes:
            book.call(key,request('probe',key[1]))
            print(key,{k:v for k,v in book.done[key].items() if k!='text'})
        return
    check(all(k in book.done for k in probes),'preflight missing')
    metadata(book.db,'effort',effort)
    def dispatch(counts):
        for a,i,j in jobs(w,counts):
            if (a,i,j) not in book.done:
                book.call((a,i,j),request(a,'medium' if a=='B' else effort,items[i]))
    dispatch(dict.fromkeys(ARMS,1))
    usage = {key:(r['input'],r['output']) for key,r in book.done.items()
             if key[0] in ARMS and key[2]==0}
    plan = freeze(usage,w,target)
    metadata(book.db,'freeze',plan)
    print('Frozen from first-pass usage',plan,flush=True)
    if stage=='collect':
        dispatch({a:r['k'] for a,r in plan.items()})


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('stage',choices=['preflight','pass','collect'])
    cli.add_argument('--live',action='store_true',required=True)
    cli.add_argument('--design',choices=['panel','full'],required=True)
    cli.add_argument('--effort',choices=EFFORTS,required=True)
    cli.add_argument('--confirmed-highest',action='store_true')
    cli.add_argument('--digest',required=True)
    cli.add_argument('--tokens',type=int,required=True)
    cli.add_argument('--usd',type=float,required=True)
    cli.add_argument('--retry-id',type=int)
    cli.add_argument('--confirmed-unsupported-id',type=int)
    args = cli.parse_args()
    check(args.confirmed_unsupported_id is None or
          (args.stage=='preflight' and args.effort=='high'),'explicit lower probe only')
    spec = validate(args.digest)
    limits(args.tokens,args.usd)
    check(args.stage=='preflight' or args.confirmed_highest,'confirm lab support first')
    check(os.environ.get('LAB_API_KEY'),'LAB_API_KEY missing')
    path = D/'private'
    path.mkdir(exist_ok=True,mode=0o700)
    with FileLock(str(path/'writer.lock'),timeout=0):
        dbpath = path/'lab.sqlite'
        check(dbpath.exists() or (args.stage=='preflight' and not (path/'started').exists()),
              'missing ledger')
        (path/'started').touch()
        items = {} if args.stage=='preflight' else rebuild()[0]
        with closing(sqlite3.connect(dbpath)) as db:
            book = Ledger(db,args.digest,args.tokens,args.usd,lab,args.retry_id,args.confirmed_unsupported_id)
            metadata(db,'design',args.design)
            run(book,args.stage,args.effort,panel(args.design),items,spec['sol_target'])
            print('Remaining session tokens',book.left,'cumulative USD including reserves',book.spent)


if __name__=='__main__':
    main()
