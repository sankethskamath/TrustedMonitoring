"""One fixed synthetic diagnostic while the original process is sleeping. No collection."""
import argparse
from concurrent.futures import ThreadPoolExecutor,as_completed
from contextlib import closing
import json
import sqlite3
import time

from audit import D,check,digest,sha,monitor
from collect import DB,now,billing,meta,totals,LIMIT,PROBE_LIMIT
from protocol import TEMPLATES,request,reserve,TOTAL,CAP
from personal_api import responses_body,send,LUNA

PARENT3='62c2f123652239984641bfd9b3cf728a292771bbd91027751b910afa61498905'
BEFORE='54d641e2395628ade8cce98bcbf9ff5ff104b3727bf6799426a2381b92746a32'
MATCH='8cd36060261a58126c4c8c6f9ee7fc5637d1e0c1b670fc701ed38dcbc2883982'
CHECKS=(0,1,3)
JOBS=[('chat','max',0)]+[('responses',e,j) for j in CHECKS for e in ('medium','max')]
SPEC=D/'api_check.json'


def prefix(db):
    check(digest(list(db.execute('SELECT * FROM attempts WHERE id<=6540 ORDER BY id')))==BEFORE,
          'initial observations changed')
    check(digest(list(db.execute("SELECT * FROM meta WHERE name IN ('freeze','projection','continuation') ORDER BY name")))==MATCH,
          'frozen allocation or projection changed')


def specification():
    files=['api_check_test.py','probe_api.py','personal_api.py','API_CHECK.md','continuation.json']
    return dict(previous_run=PARENT3,previous_attempts=BEFORE,frozen_meta=MATCH,jobs=[list(j) for j in JOBS],
                files={name:sha((D/name).read_bytes()) for name in files})


def requests():
    for api,e,j in JOBS:
        chat=request('probe',e,case=j)
        body=responses_body(chat) if api=='responses' else chat
        yield (api,e,j),chat,body


def book(db,run):
    # The waiting process never writes during its sleep. SQLite grants exactly one
    # writer this transition. Any second run sees the inserted rows and stops.
    with db:
        db.execute('BEGIN IMMEDIATE')
        s=meta(db,'scheduler')
        check(s['stage']=='waiting for lab' and s['cooldown']>time.time()+1800 and
              meta(db,'continuation')==PARENT3 and meta(db,'api_check') is None,'collector not safely idle')
        prefix(db)
        check(db.execute('SELECT count(*),sum(result is null) FROM attempts').fetchone()==(6540,0),
              'pending work or duplicate diagnostic')
        used=totals(db)
        tokens=sum(v['tokens'] for v in used.values())
        personal=used['personal']['nanos']
        probes=used['personal']['probe']
        # This protects even a pre-amendment process resuming after an interruption.
        db.execute("""CREATE TRIGGER IF NOT EXISTS budget_on_sleep_resume BEFORE INSERT ON attempts
            WHEN json_extract(NEW.start,'$.run')='""" + PARENT3 + """'
            BEGIN
              SELECT CASE WHEN (SELECT sum(tokens) FROM attempts)+NEW.tokens>50000000 OR
              (NEW.provider='personal' AND (SELECT sum(nanos) FROM attempts WHERE provider='personal')+
                 171250+NEW.nanos>15000000000) THEN RAISE(ABORT,'cumulative cap') END;
            END""")
        db.execute("INSERT INTO meta VALUES ('api_check',?)",(json.dumps(run),))
        tickets=[]
        for k,chat,body in requests():
            api,e,j=k
            n,c=reserve(chat)
            money=round(c*1e9)
            tokens+=n
            personal+=money
            probes+=money
            check(tokens<=TOTAL and personal<=LIMIT and probes<PROBE_LIMIT,'diagnostic cap')
            job=('probe','check-'+api+'-'+e,j)
            event=dict(run=run,job=job,at=now(),request=digest(chat),wire=digest(body),model=LUNA,
                api=api,provider='personal',prompt=sha(TEMPLATES['B'].encode()),effort=e,
                limit=CAP,reserve_tokens=n,reserve_usd=c,retry_of=None)
            ident=db.execute("""INSERT INTO attempts(job,start,provider,tokens,nanos,probe)
                 VALUES (?,?,'personal',?,?,1)""",(json.dumps(job),json.dumps(event),n,money)).lastrowid
            tickets.append((ident,k,body,n,money))
    return tickets


def reconcile(db,ticket,r):
    ident,(api,e,j),body,n,c=ticket
    result=dict(r,attempt=ident,end=now(),provider='personal',api=api)
    ok=not result.get('error')
    if ok:
        i,o,h=(r.get(v) for v in ('input','output','reasoning'))
        valid=(type(i)==type(o)==int and 0<i<=n-CAP and 0<o<=CAP and r.get('reported_total')==i+o)
        if valid:
            n=i+o
            c,valid=billing(r)
            result.update(cost=(i*100+o*500)/1e9,personal_list_usd=(i*100+o*500)/1e9,
                personal_upper_usd=c/1e9,personal_estimated_usd=c/1e9 if valid and
                r.get('cached') is not None and r.get('writes') is not None else None)
        score,status=monitor.classify(r.get('text'),r.get('finish'))
        valid=(valid and type(h)==int and 0<h<o and r.get('finish')=='stop' and status=='ok'
               and '<reasoning>' in r['text'] and '</reasoning>' in r['text'] and r.get('served')==LUNA
               and r.get('effective_effort') in (None,e) and r.get('tier') in ('default','standard',None)
               and (api=='chat' or (r.get('effort_echo')==e and r.get('returned_limit')==CAP)))
        result.update(score=score,status=status,blocked=not valid)
    with db:
        check(db.execute("""UPDATE attempts SET result=?,terminal=?,tokens=?,nanos=?
             WHERE id=? AND result IS NULL""",(json.dumps(result),ok,n,c,ident)).rowcount==1,'duplicate result')
    return result


def evidence(data):
    chat=data['chat','max',0]
    if chat.get('error'):
        check(chat.get('http')==400 and chat.get('code')=='unsupported_value','unexpected chat error')
    else:
        check(not chat['blocked'],'unexpected chat response')
    pairs=[]
    for j in CHECKS:
        pair=[data['responses',e,j] for e in ('medium','max')]
        check(all(not r.get('error') and r.get('blocked') is False for r in pair),'responses check failed')
        pairs.append([r['reasoning'] for r in pair])
    check(sum(h>m for m,h in pairs)>=2 and sum(h-m for m,h in pairs)>0,'weak effort signal')
    return pairs


def inspect(db):
    data={}
    for ident,start,result in db.execute('SELECT id,start,result FROM attempts WHERE id BETWEEN 6541 AND 6547 ORDER BY id'):
        s=json.loads(start)
        check(s['run']==meta(db,'api_check') and result,'missing diagnostic')
        key=(s['api'],s['effort'],s['job'][2])
        data[key]=r=json.loads(result)
        print(ident,key,{k:r[k] for k in ('http','param','names_max','supported','code','served','tier','effort_echo',
             'returned_limit','input','output','reasoning','cached','writes','status','blocked') if k in r})
    check(list(data)==JOBS,'diagnostic grid')
    print('Matched reasoning counts',evidence(data))
    print('Cumulative',totals(db))


def run(db,fp):
    key=monitor.read_key('OPENAI_API_KEY')
    tickets=book(db,fp)
    def perform(t):
        start=time.monotonic()
        result=send(key,t[2],diagnostic_chat=t[1][0]=='chat')
        return dict(result,latency=time.monotonic()-start)
    with ThreadPoolExecutor(max_workers=len(tickets)) as pool:
        calls={pool.submit(perform,t):t for t in tickets}
        for f in as_completed(calls):
            reconcile(db,calls[f],f.result())
    inspect(db)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--live-digest')
    cli.add_argument('--inspect',action='store_true')
    args=cli.parse_args()
    if args.inspect:
        with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as db:
            inspect(db)
    else:
        from protocol import validate
        validate(PARENT3)
        spec=specification()
        fp=digest(spec)
        if args.live_digest:
            check(args.live_digest==fp and spec==json.loads(SPEC.read_text()),'diagnostic digest')
            with closing(sqlite3.connect(DB.as_uri()+'?mode=rw',uri=True,timeout=60)) as db:
                run(db,fp)
        else:
            SPEC.write_text(json.dumps(spec,sort_keys=True,indent=2)+'\n')
            print('Check SHA-256',fp)
