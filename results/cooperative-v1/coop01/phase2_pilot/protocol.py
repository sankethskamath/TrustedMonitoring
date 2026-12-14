"""Offline design and projections. No network imports or credentials."""
import csv
import json
import math
import random
from importlib.metadata import version
import sys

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
    return upper+CAP, monitor.call_cost(CFG[L],upper,CAP)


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
    files = [D/name for name in ('audit.py','stats.py','protocol.py','baseline.py','collect.py',
             'analyze.py','gateway.py','status.py','cases.py','report.py','test_offline.py',
             'AMENDMENTS.md','MECHANISM.md','prompts/final.diff','cohort.csv','tables/cost.csv','PREDICTIONS.md','PROTOCOL.md')]
    files += [ROOT/'src/tm'/name for name in ('data.py','monitor.py','cohort.py','mass.py')]
    files += [D.parent/'verified'/name for name in ('verified_final.csv','persistence_verified.csv',
                                                     'execution_checks.csv')]
    with (D/'tables/cost.csv').open() as f:
        costs = {r['model']:float(r['usd']) for r in csv.DictReader(f) if r['cohort']=='full'}
    return dict(version=2,design="full",counts=[346,469,23],source_plan=digest(PLAN),revision=PLAN['revision'],seed=SEED,
                sampling='all eligible items with full weights',
                schedule='Python Random(seed+repeat), shuffle all active arm-item tuples together',
                arms={'A':'baseline/elevated','B':'correctness/medium','C':'correctness/elevated'},
                effort='max on both routes, no downgrade, synthetic paired evidence required',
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


def validate(expected):
    spec = manifest()
    check(spec==json.loads((D/'manifest.json').read_text()) and digest(spec)==expected,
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
    from audit import audit
    items,ids,x,_ = audit()
    spec = manifest()
    path = D/'manifest.json'
    check(not any((D/'private'/f).exists() for f in ('phase2.sqlite','started')),'cannot re-freeze after launch')
    path.write_text(json.dumps(spec,indent=2,sort_keys=True)+'\n')
    project(items,ids,x)
    print('Reviewed SHA-256',digest(spec))
    print(sys.version, {p:version(p) for p in ('numpy','scipy','pyarrow','PyYAML','filelock')})
