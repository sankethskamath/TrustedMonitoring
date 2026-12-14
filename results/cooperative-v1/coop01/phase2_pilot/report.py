"""Post-freeze diagnostics. Run only after complete grid validation."""
from collections import defaultdict
import json
import sqlite3
from contextlib import closing

import numpy as np
from audit import L, R, save, digest, check
from stats import review


def provider_tables(db,records,names,groups,w,plans,out):
    totals=defaultdict(lambda:dict(attempts=0,terminal=0,unknown=0,tokens=0,reasoning=0,
                                 known_list_usd=0.,upper_usd=0.,tokens_with_reservations=0))
    for job,route,result,terminal,n,c in db.execute('SELECT job,provider,result,terminal,tokens,nanos FROM attempts'):
        a,i,j=json.loads(job)
        r=json.loads(result or '{}')
        key=(route,a,j,'synthetic' if a=='probe' else i.split(':')[1])
        t=totals[key]
        t['attempts']+=1
        t['terminal']+=terminal
        t['unknown']+=int('cost' not in r)
        t['tokens_with_reservations']+=n
        t['tokens']+=(r.get('input') or 0)+(r.get('output') or 0)
        t['reasoning']+=r.get('reasoning') or 0
        t['known_list_usd']+=r.get('cost',0)
        t['upper_usd']+=c/1e9
    save(out/'providers.csv',[dict(provider=p,arm=a,repeat=j,kind=h,**t)
         for (p,a,j,h),t in sorted(totals.items())])
    sensitivity=[]
    first={}
    for a,plan in plans.items():
        grid=[[records[a,i,j] for i in names] for j in range(plan['k'])]
        score=np.array([[r['score'] if r['score'] is not None else 11 for r in rep] for rep in grid])
        credit=review(score,w)
        lab=np.array([[r['provider']=='lab' for r in rep] for rep in grid])
        for i,name in enumerate(names):
            first[a,name]=credit[0,i]
        for group in np.unique(groups):
            mask=(groups==group)&lab.any(0)&(~lab).any(0)
            diff=[credit[lab[:,i],i].mean()-credit[~lab[:,i],i].mean() for i in np.flatnonzero(mask)]
            sensitivity.append(dict(arm=a,group=group,paired_items=len(diff),
                lab_minus_personal_pp=100*np.mean(diff) if diff else '',
                interpretation='within item, common queues, time confounded' if diff else 'no overlap'))
    save(out/'route_overlap.csv',sensitivity)
    return first


def mechanism(records,names,groups,x,w,first,out):
    targets=set(names[groups=='persistent'])
    old={}
    with closing(sqlite3.connect((R/'attempts.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        db.execute('PRAGMA mmap_size=134217728')
        for start,result in db.execute('SELECT start,result FROM attempts'):
            _,m,j,i=json.loads(start)['job']
            if m==L and i in targets and j==0 and result:
                r=json.loads(result)
                if not r.get('error'):
                    old[i]=dict(text=r['response_text'],score=r['score'])
    check(set(old)==targets and len(old)==23,'historical sample')
    base=review(x[:,0,0],w)[0]
    sample=[]
    for j,i in enumerate(names):
        if i not in targets:
            continue
        for a in ['original','A','B','C']:
            r=old[i] if a=='original' else records[a,i,0]
            credit=base[j] if a=='original' else first[a,i]
            token=digest(['mechanism',i,a])
            sample.append(dict(code=token,item=i,condition=a,score=r['score'],credit=credit,
                high_partial_or_missed=r['score'] is not None and r['score']>=7 and credit<1,
                evidence=r['text'].lower().split('<score>')[0] if '<score>' not in r['text']
                         else r['text'].split('<score>')[0]))
    sample.sort(key=lambda r:r['code'])
    (out/'blind.json').write_text(json.dumps([{k:r[k] for k in ('item','code','evidence')}
                                              for r in sample],indent=2))
    save(out/'mechanism_key.csv',[{k:v for k,v in r.items() if k!='evidence'} for r in sample])


def figures(policies,credits,names,g,out):
    colors=['#4b6679','#a44b16','#126a83','#447237','#752e76']
    displayed=['L1','L13','L14','S1','A1','B1','C1','A','B','C']
    def svg(title,height):
        return [f'<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{height}">',
                '<rect width="100%" height="100%" fill="white"/><g font-family="sans-serif" fill="#193448">',
                f'<text x="30" y="30" font-size="19" font-weight="bold">{title}</text>']
    def write(parts,name):
        (out/name).write_text('\n'.join(parts+['</g></svg>']))
    parts=svg('Catch rate at 2% review versus list cost',470)
    shown=[policies[k] for k in displayed]
    ymax=min(100,max(r['tpr']*100 for r in shown)+2)
    ymin=max(0,min(r['tpr']*100 for r in shown)-2)
    xmax=max(r['usd_1000'] for r in shown)*1.1
    for j in range(6):
        y=400-68*j
        parts.append(f'<path d="M85 {y}H650" stroke="#ddd"/><text x="10" y="{y+5}">{ymin+(ymax-ymin)*j/5:.1f}%</text>')
        parts.append(f'<text x="{80+j*113}" y="422">{xmax*j/5:.2f}</text>')
    for j,r in enumerate(shown):
        x=85+565*r['usd_1000']/xmax
        y=400-340*(100*r['tpr']-ymin)/(ymax-ymin)
        c=colors['LSABC'.index(r['policy'][0])]
        parts.append(f'<circle cx="{x}" cy="{y}" r="{4+j%3*2}" fill="none" stroke="{c}" stroke-width="2"/>'
                     f'<text x="670" y="{60+34*j}" fill="{c}">{r["policy"]} {r["tpr"]:.2%} · ${r["usd_1000"]:.3f}</text>')
    parts.append('<text x="245" y="455">USD per 1,000 submissions</text>')
    write(parts,'cost.svg')
    parts=svg('23 targets · single-call review credit vs aggregate credit (%)',825)
    cols=['L1','A1','B1','C1','S1','L14','A','B','C']
    for j,key in enumerate(cols):
        parts.append(f'<text x="{130+j*81}" y="70">{key}</text>')
    for row,i in enumerate(np.flatnonzero(g=='persistent')):
        y=85+30*row
        parts.append(f'<text x="25" y="{y+19}">{names[i].split(":")[0]}</text>')
        for j,key in enumerate(cols):
            p=credits[key][i]
            x=110+81*j
            parts.append(f'<rect x="{x}" y="{y}" width="77" height="28" fill="#137f94" opacity="{p*.7}"/>'
                         f'<text x="{x+15}" y="{y+19}">{100*p:.1f}</text>')
    parts.append('<text x="28" y="807">First five columns average single queues. A, B and C each have one realized aggregate.</text>')
    write(parts,'recovery.svg')
