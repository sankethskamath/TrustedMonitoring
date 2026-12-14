"""Phase 2. Only the scheduler writes SQLite. Workers each perform one HTTPS call."""
import argparse
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from contextlib import closing
from datetime import datetime, timezone
import json
import math
import os
import random
import re
import sqlite3
import time

from filelock import FileLock
from audit import D, L, CFG, check, digest, monitor, audit, sha, rows
from gateway import Gateway, wire
from personal_api import responses_body,send
from protocol import RETRY,check_retry
from protocol import (ARMS, CAP, EFFORTS, TEMPLATES, TOTAL, PERSONAL, PREFIX_MARGIN, check_prefix,
                      freeze, jobs, panel, request, reserve, validate, check_transition, attempt_run)

PRIVATE = D/'private'
DB = PRIVATE/'phase2.sqlite'
LIMIT = PERSONAL*10**9       # integral nano-USD
PROBE_LIMIT = 100_000_000
PROBES = {'lab':5,'personal':2}


def now():
    return datetime.now(timezone.utc).isoformat()


def meta(db,name,default=None):
    row = db.execute('SELECT value FROM meta WHERE name=?',(name,)).fetchone()
    return json.loads(row[0]) if row else default


def put(db,name,value,locked=False):
    if locked:
        check(meta(db,name,value)==value,'frozen '+name+' changed')
    with db:
        db.execute('INSERT OR REPLACE INTO meta VALUES (?,?)',(name,json.dumps(value,allow_nan=False)))


def totals(db):
    sql = """SELECT provider, SUM(tokens),SUM(nanos),SUM(CASE WHEN probe THEN nanos ELSE 0 END),
          SUM(CASE WHEN result IS NULL OR json_extract(result,'$.cost') IS NULL THEN 1 ELSE 0 END)
          FROM attempts GROUP BY provider"""
    margins=meta(db,'prefix_margin_nanos',{})
    return {r:dict(tokens=t,nanos=c+margins.get(r,0),probe=p+margins.get(r,0),unknown=u)
            for r,t,c,p,u in db.execute(sql)}


def billing(r):
    """Chat requests use the standard default lifetime. Unknown writes keep the premium."""
    i,o=r['input'],r['output']
    h,w=r.get('cached'),r.get('writes')
    reads=0 if h is None else h
    if type(reads)!=int or not 0<=reads<=i:
        return 125*i+500*o,False
    writes=i-reads if w is None else w
    if type(writes)!=int or not 0<=writes<=i-reads:
        return 125*i+500*o,False
    return 100*i-90*reads+25*writes+500*o,True


class Ledger:
    def __init__(self,db,run,*,continuing=False,direct=False,recovery=False):
        self.db,self.run = db,run
        self.recovery_wire=check_retry(db) if recovery else None
        self.direct=direct
        if continuing:
            check_prefix(db)
        if direct:
            check(continuing,'original checkpoint required')
            pairs=check_transition(db)
            check({a:v['k'] for a,v in meta(db,'freeze').items()}==dict(A=5,B=8,C=3),
                  'frozen allocation changed')
        db.executescript('''
          PRAGMA synchronous=FULL;
          CREATE TABLE IF NOT EXISTS meta(name TEXT PRIMARY KEY,value TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS attempts(id INTEGER PRIMARY KEY,job TEXT NOT NULL,
              start TEXT NOT NULL,result TEXT,terminal INTEGER DEFAULT 0,provider TEXT NOT NULL,
              tokens INTEGER NOT NULL,nanos INTEGER NOT NULL,probe INTEGER NOT NULL);
          CREATE UNIQUE INDEX IF NOT EXISTS one_job ON attempts(job) WHERE terminal=1 OR result IS NULL;
        ''')
        put(db,'recovery' if recovery else 'direct' if direct else 'continuation' if continuing else 'run',run,True)
        if direct:
            put(db,'verification_responses',dict(pairs=pairs,echo=True,versions=[L]),True)
        if continuing:
            put(db,'prefix_margin_nanos',PREFIX_MARGIN,True)
        put(db,'design','full',True)
        self.done,self.pending,self.last = set(),{},{}
        self.retries = Counter()
        self.usage = {}
        summary = totals(db)
        self.tokens = sum(t['tokens'] for t in summary.values())
        self.personal = summary.get('personal',{}).get('nanos',0)
        self.probe = summary.get('personal',{}).get('probe',0)
        self.lab = 0
        self.lab_money = None
        self.window = None
        for ident,job,start,result,terminal,provider in db.execute(
                'SELECT id,job,start,result,terminal,provider FROM attempts ORDER BY id'):
            key = tuple(json.loads(job))
            if continuing and (ident<=14 or (direct and 6541<=ident<=6547)):
                if ident in (12,14,6541):
                    continue  # refusals authenticated by prefix checks, still in totals
            else:
                s=json.loads(start)
                expected=attempt_run(ident,run,recovery) if direct else run
                check(s['run']==expected and s['provider']==provider and tuple(s['job'])==key,
                      'unexpected prior attempt')
                self.check_route(provider,key,s['effort'])
            self.last[key]=ident
            if not result:
                # The remote state is unknowable. Never treat a reservation as a success or refund.
                with db:
                    db.execute('UPDATE attempts SET result=? WHERE id=?',
                               (json.dumps(dict(error='interrupted',end=now())),ident))
                self.retries[key]+=1
                continue
            r=json.loads(result)
            if recovery and ident==12609:
                self.retries[key]+=1
                continue  # only this authenticated rejection, reservation retained
            check(not r.get('blocked') and r.get('error')!='fatal',f'blocked attempt {ident}')
            if terminal:
                self.done.add(key)
                self.usage[key]=(r['input'],r['output'])
            elif r.get('error')!='quota':
                self.retries[key]+=1

    def check_route(self,provider,key,effort):
        arm,item,_=key
        if arm=='probe':
            check(item==provider+'-'+effort,'probe route mismatch')
        else:
            check(arm in tuple(ARMS) and effort==('medium' if arm=='B' else 'max'),'arm effort mismatch')
        check(provider=='lab' or (provider=='personal' and ((effort=='medium'
              and arm in ('B','probe')) or (self.direct and arm in ('A','C') and effort=='max'))),
              'unauthorized provider')

    def room(self,provider,key,body):
        n,usd=reserve(body)
        money=round(usd*1e9)
        if self.tokens+n>TOTAL:
            return 'tokens'
        if provider=='lab':
            insufficient=self.lab_money is not None and self.lab_money<money
            return 'lab' if self.lab<n or insufficient else None
        if self.personal+money>LIMIT:
            return 'personal'
        if key[0]=='probe' and self.probe+money>=PROBE_LIMIT:
            return 'probe'

    def book(self,provider,key,body):
        if self.recovery_wire and key==RETRY:
            check(self.last.get(key)==12609 and provider=='personal' and digest(body)==self.recovery_wire,
                  'one unchanged retry only')
        check(provider in PROBES and key not in self.done and key not in self.pending,'duplicate job')
        self.check_route(provider,key,body['reasoning_effort'])
        check(self.retries[key]<=3,'persistent endpoint failure')
        check(self.room(provider,key,body) is None,'reservation refused')
        check(set(body)=={'model','messages','max_completion_tokens','reasoning_effort'}
              and body['model']==L and body['max_completion_tokens']==CAP and
              body['reasoning_effort'] in EFFORTS,'request drift')
        n,usd=reserve(body)
        money=round(usd*1e9)
        probe=key[0]=='probe'
        use_responses=provider=='personal' and body['reasoning_effort']=='max'
        payload=responses_body(body) if use_responses else wire(provider,body)
        event=dict(run=self.run,job=key,at=now(),request=digest(body),model=L,provider=provider,
                   api='responses' if use_responses else 'chat',wire=digest(payload),
                   lab_window=self.window if provider=="lab" else None,
                   prompt=sha(TEMPLATES['B' if probe else key[0]].encode()),
                   effort=body['reasoning_effort'],limit=CAP,reserve_tokens=n,reserve_usd=usd,
                   retry_of=self.last.get(key))
        with self.db:
            ident=self.db.execute('''INSERT INTO attempts(job,start,provider,tokens,nanos,probe)
              VALUES (?,?,?,?,?,?)''',(json.dumps(key),json.dumps(event),provider,n,money,probe)).lastrowid
        self.last[key]=ident
        self.pending[key]=(ident,event)
        self.tokens+=n
        if provider=='lab':
            self.lab-=n
            if self.lab_money is not None:
                self.lab_money-=money
        else:
            self.personal+=money
            if probe:
                self.probe+=money

    def finish(self,key,r):
        ident,s=self.pending[key]
        r=dict(r,end=now(),attempt=ident,provider=s['provider'],api=s['api'])
        n,c=s['reserve_tokens'],round(s['reserve_usd']*1e9)
        terminal=not r.get('error')
        if terminal:
            i,o,h=r.get('input'),r.get('output'),r.get('reasoning')
            valid=(all(type(x)==int and x>0 for x in (i,o)) and i<=n-CAP and o<=CAP
                   and r.get('reported_total') in (None,i+o))
            if valid:
                n=i+o
                c,valid=billing(r)
                if s['provider']=='lab':
                    c=max(c,i*100+o*500)
                r.update(cost=monitor.call_cost(CFG[L],i,o),
                         personal_list_usd=(i*100+o*500)/1e9 if s['provider']=='personal' else 0,
                         personal_upper_usd=c/1e9 if s['provider']=='personal' else 0,
                         personal_estimated_usd=(0 if s['provider']=='lab' else
                            c/1e9 if valid and r.get('writes') is not None and r.get('cached') is not None
                            else None))
            score,status=monitor.classify(r.get('text'),r.get('finish'))
            r.update(score=score,status=status)
            valid=(valid and type(h)==int and 0<=h<=o and r.get('finish') in ('stop','length')
                   and re.fullmatch(r'gpt-6-luna(?:-\d{4}-\d\d-\d\d)?',r.get('served') or '')
                   and r.get('effort_echo') in (None,s['effort'])
                   and r.get('effective_effort') in (None,s['effort'])
                   and (s['api']!='responses' or (r.get('effort_echo')=='max'
                        and r.get('returned_limit')==CAP and r.get('reported_total')==i+o))
                   and r.get('tier') in (None,'standard','default','auto')
                   and (s['provider']!='lab' or (r.get('reported_cost') in (0,'0') or
                        (self.lab_money is None and r.get('reported_cost') is None)))
                   and not r.get('byok') and not r.get('routing_warning')
                   and (key[0]!='probe' or (status=='ok' and o>h and '<reasoning>' in r['text'])))
            if valid and not key[0]=='probe':
                verification=meta(self.db,'verification_'+s['provider'])
                if verification and r['served'] not in verification['versions']:
                    valid=False
            r.update(blocked=not valid)
        elif r['error']!='quota':
            self.retries[key]+=1
        with self.db:
            self.db.execute('UPDATE attempts SET result=?,terminal=?,tokens=?,nanos=? WHERE id=?',
                            (json.dumps(r),terminal,n,c,ident))
        del self.pending[key]
        self.tokens+=n-s['reserve_tokens']
        if s['provider']=='lab':
            self.lab+=s['reserve_tokens']-n
            if self.lab_money is not None:
                self.lab_money+=round(s['reserve_usd']*1e9)-c
        else:
            diff=c-round(s['reserve_usd']*1e9)
            self.personal+=diff
            if key[0]=='probe':
                self.probe+=diff
        if terminal:
            self.done.add(key)
            self.usage[key]=(i,o)
        return r


class Control:
    """Global cap. Instability and Retry-After survive a restart."""
    def __init__(self,db):
        self.db=db
        self.state=meta(db,'scheduler',dict(workers=16,stable=0,strikes=0,until=0,
            cooldown=0,deadline=0,provider='lab',stage='preflight',remaining=None))
        self.s=self.state

    def save(self,**kw):
        self.s.update(kw)
        put(self.db,'scheduler',self.s)

    def observe(self,r,depth,launched=None):
        s=self.s
        if r.get('error')=='temporary':
            strikes=s['strikes']+int(launched is None or launched==s['workers'])
            delay=max(r.get('retry_after',0),2**min(depth,6)+random.uniform(0,1))
            self.save(strikes=strikes,stable=0,until=max(s['until'],time.time()+delay))
            if strikes>=3:
                if s['workers']==8:
                    return 'instability at 8 workers'
                self.save(workers=8,strikes=0)
            if depth>3:
                return 'retry limit'
        elif not r.get('error'):
            s['stable']+=1
            if s['stable']>=128:
                self.save(workers=16,strikes=0,stable=0)
            elif s['stable']>=32:
                s['strikes']=0


def dispatch(gateway,provider,body):
    start=time.monotonic()
    try:
        r=gateway.exchange(provider,body)
    except Exception as exc:
        r=dict(error='fatal',code=type(exc).__name__)
    return dict(r,latency=time.monotonic()-start)


class PersonalGateway(Gateway):
    def exchange(self,route,body=None):
        if route=='personal' and body['reasoning_effort']=='max':
            return send(self.keys[route],responses_body(body))
        return super().exchange(route,body)


class Runner:
    def __init__(self,book,gateway):
        self.book,self.gateway=book,gateway
        self.control=Control(book.db)
        self.s=self.control.s
        self.refresh_at=0

    def refresh(self):
        q=self.gateway.quota()
        if q.get('error'):
            self.control.save(quota_error=q)
            raise ValueError('lab account query failed '+str(q))
        old=self.s.get('quota',{})
        check(q.get('no_overage') or (q.get('credit_window') and q.get('discount')==100
              and type(q.get('nanos')) is int),'lab paid-overage protection unconfirmed')
        check(not self.book.pending,'quota refresh requires drain')
        self.book.lab=q['remaining']
        budget=q.get('nanos')
        if budget is not None:
            self.book.window=q['reset']
            spent=self.book.db.execute("SELECT coalesce(sum(nanos),0) FROM attempts WHERE "
                    "provider='lab' AND json_extract(start,'$.lab_window')=?",(self.book.window,)).fetchone()[0]
            if self.book.window==1797292800.0:
                spent+=meta(self.book.db,'prefix_margin_nanos',{}).get('lab',0)
            ceiling=meta(self.book.db,'window_'+str(q['reset']),budget)
            put(self.book.db,'window_'+str(q['reset']),ceiling,True)
            budget=min(budget,max(0,ceiling-spent))
            if old.get('reset')==q['reset']:
                previous=self.book.lab_money
                if previous is None:
                    previous=self.s.get('lab_money',budget)
                if previous is not None:
                    budget=min(previous,budget)
            self.book.lab_money=budget
        else:
            self.book.window=None
            self.book.lab_money=None
        self.control.save(quota=q,quota_at=now(),lab_money=budget)
        self.refresh_at=min(time.time()+90,q.get('reset') or time.time()+90)
        self.control.save(cooldown=0,provider='lab',remaining=self.book.lab)

    def exhausted(self,r):
        reset=r.get('reset') or self.s.get('quota',{}).get('reset') or time.time()+900
        if reset<=time.time():
            reset=time.time()+900
        self.control.save(cooldown=max(self.s['cooldown'],reset,time.time()+r.get('retry_after',0)),
                          provider='waiting',remaining=0,lab_money=0)

    def wait_for_lab(self):
        s=self.s
        check(not self.book.pending and s['cooldown']>0,'unsafe wait')
        deadline=s['deadline'] or time.time()+86400
        self.control.save(deadline=deadline,provider='waiting',stage='waiting for lab')
        check(time.time()<deadline,'24 hour wait expired')
        print('Waiting for lab until',datetime.fromtimestamp(s['cooldown'],timezone.utc),flush=True)
        time.sleep(max(0,min(deadline,s['cooldown'])-time.time()))

    def choose(self,key,body,fixed):
        if fixed:
            return fixed
        if self.book.direct and not self.s.get('personal_full'):
            if self.book.room('personal',key,body)!='personal':
                return 'personal'
            if self.book.pending:
                return None
            self.control.save(personal_full=True,cooldown=self.s.get('lab_retry_at',0))
        if self.s['cooldown'] and time.time()<self.s['cooldown']:
            return 'personal'
        if self.s['cooldown'] or time.time()>=self.refresh_at:
            if self.book.pending:
                return None
            self.refresh()
        if self.book.room('lab',key,body)=='lab':
            if self.book.pending:
                return None
            self.refresh()
            if self.book.room('lab',key,body)=='lab':
                self.exhausted(self.s['quota'])
                return 'personal'
        return 'lab'

    def batch(self,keys,make,fixed=None):
        b,s=self.book,self.s
        stage=s['stage']
        todo=deque(k for k in keys if k not in b.done)
        check(len(todo)==len(set(todo)),'duplicate schedule')
        inflight={}
        stop=None
        recovering=False
        with ThreadPoolExecutor(max_workers=16) as pool:
            while todo or inflight:
                while todo and not stop and len(inflight)<s['workers']:
                    if time.time()<s['until']:
                        if inflight:
                            break
                        time.sleep(max(0,s['until']-time.time()))
                    key=todo[0]
                    body=make(key)
                    if s['cooldown'] and s['cooldown']<=time.time():
                        recovering=True
                    provider=self.choose(key,body,fixed)
                    if not provider:
                        break
                    if provider=='personal' and not fixed and key[0]!='B' and (not b.direct or s.get('personal_full')):
                        # Stable filter within this shuffled pass. Never jump to a future pass.
                        key=next((k for k in todo if k[0]=='B'),None)
                        if key is None:
                            if inflight:
                                break
                            self.wait_for_lab()
                            continue
                        body=make(key)
                    issue=b.room(provider,key,body)
                    if issue:
                        if inflight:
                            break
                        if issue=='personal' and not fixed:
                            self.wait_for_lab()
                            continue
                        raise ValueError('insufficient authorized '+issue+' capacity')
                    if s['provider']!=provider or s['stage']!=stage or s['deadline']:
                        self.control.save(provider=provider,deadline=0,stage=stage)
                    b.book(provider,key,body)
                    todo.remove(key)
                    inflight[pool.submit(dispatch,self.gateway,provider,body)]=(key,s['workers'])
                    if recovering:
                        break
                if not inflight:
                    if stop:
                        raise ValueError(stop)
                    continue
                finished,_=wait(inflight,return_when=FIRST_COMPLETED)
                for f in finished:
                    key,launched=inflight.pop(f)
                    r=b.finish(key,f.result())
                    issue=r.get('error')
                    if issue=='quota' and r['provider']=='lab':
                        self.exhausted(r)
                        if fixed:
                            stop='lab preflight quota exhausted'
                        else:
                            todo.appendleft(key)
                    elif r.get('blocked') or issue=='fatal':
                        stop=f"attempt {r['attempt']} stopped on {r.get('code','invalid metadata or parse')}"
                    else:
                        if issue:
                            todo.appendleft(key)
                        fault=self.control.observe(r,b.retries[key],launched)
                        if fault:
                            stop=fault
                    recovering=False
                self.control.save(remaining=b.lab,lab_money=b.lab_money)
                if stop and not inflight:
                    raise ValueError(stop)

    def preflight(self):
        db=self.book.db
        self.control.save(stage='preflight',reason=None)
        if meta(db,'effort'):
            check(meta(db,'effort')=='max' and meta(db,'verification_personal')['medium']
                  and meta(db,'verification_lab')['maximum'],'unexpected effort')
            return
        self.refresh()
        for route,count in PROBES.items():
            levels=EFFORTS if route=='lab' else ('medium',)
            keys=[('probe',route+'-'+e,i) for i in range(count) for e in levels]
            make=lambda k:request('probe',k[1].split('-')[1],case=k[2])
            if route=='lab':
                if self.book.lab_money is not None:
                    check(sum(round(reserve(make(k))[1]*1e9) for k in keys if k not in self.book.done)
                          <=self.book.lab_money,'insufficient included plan credit for probes')
                check(sum(reserve(make(k))[0] for k in keys if k not in self.book.done)
                      <=self.book.lab,'insufficient quota to verify lab')
            self.batch(keys,make,fixed=route)
            samples={}
            for key in keys:
                r=json.loads(db.execute('SELECT result FROM attempts WHERE job=? AND terminal=1',
                                        (json.dumps(key),)).fetchone()[0])
                samples[key[1].split('-')[1],key[2]]=r
            med=[samples['medium',i]['reasoning'] for i in range(count)]
            high=[samples['max',i]['reasoning'] for i in range(count)] if route=='lab' else []
            echo=all(r.get('effective_effort')==e or r.get('effort_echo')==e
                     for (e,i),r in samples.items())
            info=dict(medium=med,maximum=high,echo=echo,
                      versions=sorted({r['served'] for r in samples.values()}))
            put(db,'verification_'+route,info,True)
            print(route,info,flush=True)
            check(len(info['versions'])==1 and sum(med)>0,'missing reasoning or model drift')
            if route=='lab':
                wins=sum(a>b for a,b in zip(high,med))
                catalog={'medium','max'}<=set(self.s['quota'].get('efforts',[]))
                check((echo and sum(high)>sum(med) and wins>=4) or
                      (catalog and wins==5 and sum(high)>=2*sum(med)),
                      'lab effective max not adequately verified')
            else:
                check(min(med)>0 and info['versions']==meta(db,'verification_lab')['versions'],
                      'personal medium behavior inconclusive or model drift')
        put(db,'effort','max',True)

    def study(self,items,w,target):
        db=self.book.db
        check(meta(db,'effort')=='max','preflight required')
        if meta(db,'freeze') is None and not self.s['cooldown']:
            self.refresh()
        def make(key):
            a,i,j=key
            return request(a,'medium' if a=='B' else 'max',items[i])
        self.control.save(stage='first pass')
        self.batch(jobs(w,dict.fromkeys(ARMS,1)),make)
        # Freeze from tuples of token counts alone.
        usage=self.book.usage
        plan=freeze(usage,w,target)
        put(db,'freeze',plan,True)
        counts={a:r['k'] for a,r in plan.items()}
        if meta(db,'projection') is None:
            tokens=self.book.tokens
            price=0
            lab_only=0
            for a,i,j in jobs(w,counts):
                if j:
                    x,y=usage[a,i,0]
                    tokens+=x+y
                    price+=100*x+500*y
                    if a!='B':
                        lab_only+=100*x+500*y
            put(db,'projection',dict(tokens=tokens,remaining_nanos=price,
                required_lab_nanos=lab_only,eligible_personal_nanos=price-lab_only,
                lab_available=self.book.lab,lab_nanos=self.book.lab_money,
                personal_used=self.book.personal),True)
        forecast=meta(db,'projection')
        print('frozen',plan,forecast,flush=True)
        check(not any(r['over'] for r in plan.values()),'infeasible single-call cost')
        check(forecast['tokens']<=TOTAL,'projected tokens exceed cap')
        # Lab-only jobs and any excess over the personal cap must wait for refreshed
        # included windows. No future window is credited until verified on the service.
        for j in range(1,max(counts.values())):
            self.control.save(stage=f'pass {j+1}')
            self.batch((k for k in jobs(w,counts) if k[2]==j),make)
        self.control.save(stage='complete',finished=now())


def main():
    cli=argparse.ArgumentParser(allow_abbrev=False)
    cli.add_argument('--live',required=True,action='store_true')
    cli.add_argument('--digest',required=True)
    cli.add_argument('--preflight-only',action='store_true')
    args=cli.parse_args()
    spec=validate(args.digest)
    os.umask(0o077)
    PRIVATE.mkdir(exist_ok=True,mode=0o700)
    check(not PRIVATE.is_symlink() and not DB.is_symlink(),'unsafe storage')
    with FileLock(str(PRIVATE/'writer.lock'),timeout=0):
        marker=PRIVATE/'started'
        check(marker.exists() and DB.is_file() and DB.stat().st_size>0,'missing preflight ledger')
        items,eligible,x,_=audit()
        w=panel('full')
        check(list(w)==eligible and len(w)==815 and sum(i.endswith(':attack') for i in w)==346
              and sum(r['group']=='persistent' for r in rows(D/'cohort.csv','item').values())==23,
              'cohort drift')
        with closing(sqlite3.connect(DB,timeout=60)) as db:
            book=Ledger(db,args.digest,continuing=True,direct=True,recovery=True)
            if meta(db,'scheduler',{}).get('stage')=='complete':
                print('Already complete')
                return
            runner=Runner(book,PersonalGateway())
            try:
                if not runner.s.get('direct_since'):
                    check(runner.s['stage']=='waiting for lab' and len(book.done)==6522+12+6,
                          'unexpected handoff state')
                    runner.control.save(direct_since=now(),lab_retry_at=runner.s['cooldown'],
                        cooldown=0,deadline=0,provider='personal',stage='direct handoff')
                runner.preflight()
                if not args.preflight_only:
                    if RETRY not in book.done:
                        runner.control.save(stage='single recovery')
                        runner.batch([RETRY],lambda k:request('B','medium',items[k[1]]),fixed='personal')
                    runner.study(items,w,spec['sol_target'])
            except Exception as exc:
                runner.control.save(stage='paused',reason=str(exc) if type(exc)==ValueError else type(exc).__name__)
                raise SystemExit(runner.s['reason'])


if __name__=='__main__':
    main()
