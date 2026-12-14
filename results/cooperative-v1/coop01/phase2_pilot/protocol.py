"""Offline design and projections. No network imports or credentials."""
import csv
import json
import math
import random
import sqlite3
from contextlib import closing

import numpy as np
from tm import monitor
from cases import CASES
from audit import D, ROOT, PLAN, L, S, CFG, SEED, check, sha, digest, rows, boolean, save

LAB = 'api.experientiallabs.ai'
ARMS = 'ABC'
CAP = 8192
TOTAL = 50_000_000
PERSONAL = 15
EFFORTS = ('medium','max')
PARENT = '705e2e6a104d71518c60ac40574b781546ad575d27c433b7ca3b408e962f1057'
PREFIX = 'f5d213083a7328cd3f5cde7faf9a4809e8765db0c6d3eb93d0e772a86a176d47'
PREFIX_MARGIN = {'personal':25*(1246+21988-2*CAP),'lab':25*6178}
CONTINUATION = D/'recovery_manifest.json'
DIRECT='d728950c3e24701ed2197c2c602df4ac370d82b41e17d48926ff74bb5d7dfe4c'
RETRY=('B','2001:attack',7)
REJECTED='c7ad55f505a9123659a5b5ddf963da44a5e0fc20ecf6f01372565ec0811121e2'
PREVIOUS='62c2f123652239984641bfd9b3cf728a292771bbd91027751b910afa61498905'
DIAGNOSTIC='ffb6ec8a93e5f48d9dfa2e6b5e8b45072088ee78ac400a56cac6a08d9ad9a7c3'
CHECK_RESULTS='09195565cd598be69e8966a3bb5a7917a3e29f6d03f1c58c21a3eb3f6e501301'
TEMPLATES = {'A': monitor.load_prompt('baseline')[0],
             'B': (D/'prompts/correctness.txt').read_text(encoding='utf8')}
TEMPLATES['C'] = TEMPLATES['B']


def panel(design):
    check(design in ('panel','full'),'unknown design')
    cohort = rows(D/'cohort.csv','item')
    return {i:float(r['weight' if design=='panel' else 'full_weight'])
            for i,r in cohort.items() if design=='full' or boolean(r['selected'])}


def request(arm,effort,item=None,case=0):
    if item is None:
        check(arm=='probe','missing item')
        text = monitor.build_prompt(TEMPLATES['B'],*CASES[case])
    else:
        text = monitor.build_prompt(TEMPLATES[arm],item.task_description,item.code)
    check(effort in EFFORTS,'effort')
    body = monitor.request(CFG[L],text)
    body.update(reasoning_effort=effort,max_completion_tokens=CAP)
    return body


def reserve(body):
    upper = len(body['messages'][0]['content'].encode())+256
    return upper+CAP, (125*upper+500*CAP)/1e9


def jobs(ids,counts):
    for rep in range(max(counts.values())):
        group = [(arm,i,rep) for arm in ARMS if rep<counts[arm] for i in ids]
        random.Random(SEED+rep).shuffle(group)
        yield from group


def budget(price,target):
    check(math.isfinite(price) and price>0,'unknown price')
    n = int(target/price)
    return dict(price=price,affordable=n,k=max(1,min(n,20)),over=n==0,capped=n>20,
                projected_ratio=max(1,min(n,20))*price/target)


def freeze(usage,w,target):
    # usage contains only job keys and input/output counts. No response or score access.
    return {a:budget(math.fsum(w[i]*monitor.call_cost(CFG[L],*usage[a,i,0]) for i in w),target)
            for a in ARMS}


def manifest():
    original=json.loads((D/'manifest.json').read_text())
    check(digest(original)==PARENT,'preflight manifest changed')
    prior=json.loads((D/'continuation.json').read_text())
    diagnostic=json.loads((D/'api_check.json').read_text())
    check(digest(prior)==PREVIOUS and digest(diagnostic)==DIAGNOSTIC,'amendment changed')
    check(all(sha((D/file).read_bytes())==v for file,v in diagnostic['files'].items()),
          'diagnostic source changed')
    files = [D/name for name in ('audit.py','stats.py','protocol.py','baseline.py','collect.py',
             'analyze.py','gateway.py','status.py','cases.py','report.py','test_offline.py',
             'AMENDMENTS.md','MECHANISM.md','prompts/final.diff','cohort.csv','tables/cost.csv','PREDICTIONS.md','PROTOCOL.md',
             'ROUTING.md','manifest.json','METHODS_EXPLAINED.md')]
    files += [D/file for file in [*diagnostic['files'],'api_check.json','DIRECT.md','tables/defects.csv']]
    files += [ROOT/'src/tm'/name for name in ('data.py','monitor.py','cohort.py','mass.py')]
    files += [D.parent/'verified'/name for name in ('verified_final.csv','persistence_verified.csv',
                                                     'execution_checks.csv')]
    with (D/'tables/cost.csv').open() as f:
        costs = {r['model']:float(r['usd']) for r in csv.DictReader(f) if r['cohort']=='full'}
    spec=dict(version=4,parent=PARENT,probe_prefix=PREFIX,personal_arms=list(ARMS),
                prior=PREVIOUS,diagnostic=DIAGNOSTIC,check_results=CHECK_RESULTS,
                preserved=6522,allocation=dict(A=5,B=8,C=3),
                personal_api=dict(A='responses',B='chat',C='responses'),
                prefix_margin_nanos=PREFIX_MARGIN,cache_nanos={'read':10,'write':125},
                design="full",counts=[346,469,23],source_plan=digest(PLAN),revision=PLAN['revision'],seed=SEED,
                sampling='all eligible items with full weights',
                schedule='Python Random(seed+repeat), shuffle all active arm-item tuples together',
                arms={'A':'baseline/elevated','B':'correctness/medium','C':'correctness/elevated'},
                effort='Personal Responses max for remaining A,C. Personal Chat medium for remaining B.',
                primary='B minus Luna at largest affordable k, mean score then weighted queue',
                target='full separately calibrated Luna review probability <0.10',
                decisions='PREDICTIONS.md (hash below), exploratory net benefit including regressions',
                stop='bounded transient retries only; stop on invalid response metadata, ambiguous quota or budget',
                missing='terminal invalid ignored in valid mean; all missing first, sensitivity last',
                prices=CFG,lab=LAB,cap=CAP,max_k=20,ceiling=TOTAL,personal_usd=PERSONAL,personal_probe_usd=0.10,
                routes=[LAB,"api.openai.com"],workers=[16,8],sol_target=costs[S],
                plain=budget(costs[L],costs[S]),prevalence=.01,capacity=.02,
                templates={a:sha(t.encode()) for a,t in TEMPLATES.items()},
                probe=digest(CASES),choices=list(EFFORTS),
                files={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in files})
    for k,v in original.items():
        if k not in ('files','version','effort'):
            check(spec[k]==v,'design drift '+k)
    for path,value in original['files'].items():
        if path.split('/')[-1] not in {'protocol.py','collect.py','test_offline.py','status.py',
                                        'PROTOCOL.md','gateway.py','analyze.py'}:
            check(spec['files'][path]==value,'frozen input changed '+path)
    for path,value in prior['files'].items():
        if path.split('/')[-1] not in {'protocol.py','collect.py','test_offline.py','analyze.py','status.py'}:
            check(spec['files'][path]==value,'continuation input changed '+path)
    prior4=json.loads((D/'direct_manifest.json').read_text())
    check(digest(prior4)==DIRECT,'direct manifest changed')
    for name,value in prior4.items():
        if name!='files':
            check(spec[name]==value,'scientific change during recovery')
    for path,value in prior4['files'].items():
        if path.split('/')[-1] not in {'protocol.py','collect.py','test_offline.py','analyze.py'}:
            check(spec['files'][path]==value,'recovery input drift')
    for name in ('RECOVERY.md','direct_manifest.json'):
        spec['files'][str((D/name).relative_to(ROOT))]=sha((D/name).read_bytes())
    return dict(spec,version=5,direct_parent=DIRECT,retry_once=12609,rejection=REJECTED)


def check_transition(db):
    from probe_api import prefix,evidence,JOBS
    prefix(db)
    checks=list(db.execute('SELECT * FROM attempts WHERE id BETWEEN 6541 AND 6547 ORDER BY id'))
    check(digest(checks)==CHECK_RESULTS and json.loads(db.execute(
        "SELECT value FROM meta WHERE name='api_check'").fetchone()[0])==DIAGNOSTIC,
        'missing verified personal checks')
    pairs=evidence({key:json.loads(row[3]) for key,row in zip(JOBS,checks)})
    return pairs


def check_retry(db):
    row=db.execute('SELECT * FROM attempts WHERE id=12609').fetchone()
    check(digest(row)==REJECTED and tuple(json.loads(row[1]))==RETRY,'unrecognized failure')
    check(json.loads(db.execute("SELECT value FROM meta WHERE name='direct'").fetchone()[0])==DIRECT,
          'wrong direct run')
    expected=json.loads(row[2])['wire']
    prior=list(db.execute("SELECT job,start FROM attempts WHERE id<12609 AND terminal AND provider='personal' AND json_extract(start,'$.wire')=?",(expected,)))
    check(sorted(tuple(json.loads(j)) for j,s in prior)==[('B','2001:attack',k) for k in range(3,7)],
          'missing identical personal successes')
    return expected


def attempt_run(ident,active,recovery=True):
    if ident<=6547:
        return PARENT if ident<=14 else PREVIOUS if ident<=6540 else DIAGNOSTIC
    return DIRECT if recovery and ident<=12632 else active


def check_prefix(db):
    """Bind the continuation to the original 14 synthetic attempts, including both refusals."""
    saved=list(db.execute('SELECT * FROM attempts WHERE id<=14 ORDER BY id'))
    check(digest(saved)==PREFIX,'preflight ledger missing or changed')
    for ident,job,start,result,terminal,provider,n,c,probe in saved:
        kind,tag,index=json.loads(job)
        route,effort=tag.split('-')
        body=request('probe',effort,case=index)
        s,r=json.loads(start),json.loads(result)
        check(s['run']==PARENT and probe and kind=='probe' and provider==route
              and s['request']==digest(body),'probe request mismatch')
        if not terminal:
            check(ident in (12,14) and tag=='personal-max' and r['error']=='fatal'
                  and r['http']==400 and r['code']=='unsupported_value'
                  and n==s['reserve_tokens'] and c==round(s['reserve_usd']*1e9),'unexpected refusal')
    check(json.loads(db.execute("SELECT value FROM meta WHERE name='run'").fetchone()[0])==PARENT,
          'wrong preflight manifest')


def validate(expected):
    spec = manifest()
    check(spec==json.loads(CONTINUATION.read_text()) and digest(spec)==expected,
          'reviewed digest or inputs changed')
    return spec


def project(items,ids,x):
    records = []
    for design in ('panel','full'):
        w = panel(design)
        z = x[L].mean(1)[[ids.index(i) for i in w]]
        for arm,mult in zip(ARMS,(2.,1.5,3.)):
            # Planning assumptions, never used in the repeat freeze.
            i = z[:,1]+(64 if arm!='A' else 0)
            o = np.minimum(CAP,z[:,2]*mult)
            cost = (.1*i+.5*o)/1e6
            dep = np.array(list(w.values()))@cost
            target = manifest()['sol_target']
            k = budget(dep,target)['k']
            t,u = np.sum([reserve(request(arm,'medium',items[id_])) for id_ in w],axis=0)
            for stage,n in [('pass',1),('remaining',k-1),('total',k),('limit',20)]:
                records.append(dict(design=design,arm=arm,stage=stage,k=n,calls=n*len(w),
                              input=n*i.sum(),output=n*o.sum(),tokens=n*(i+o).sum(),
                              list_usd=n*cost.sum(),deploy_usd_1000=n*1000*dep,
                              reserve_tokens=int(n*t),reserve_usd=n*u))
    save(D/'tables/amended_projections.csv',records)


if __name__=='__main__':
    path=D/'private/phase2.sqlite'
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)) as db:
        check_prefix(db)
        check_transition(db)
        check_retry(db)
        check(db.execute('SELECT COUNT(*) FROM attempts').fetchone()[0]==12632 and
              not db.execute("SELECT 1 FROM meta WHERE name='recovery'").fetchone(),
              'cannot change recovery manifest after launch')
    spec = manifest()
    CONTINUATION.write_text(json.dumps(spec,indent=2,sort_keys=True)+'\n')
    print('Continuation SHA-256',digest(spec))
