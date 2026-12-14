"""Secondary audit worksheets. Never execute submissions or pass responses to a service."""
from collections import defaultdict
from contextlib import closing
from hashlib import sha256
import json
import sqlite3

from summarize import PUBLIC,PRIVATE,RAW,D,read,table,validate
from evidence import mask


def key(x):
    return sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()


def prepare():
    with closing(sqlite3.connect((PRIVATE/'phase2.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        _,meta=validate(db)
        chosen=read(RAW/'audit_sample.csv')
        assert all(r['repeat']=='0' for r in chosen)
        selected={(r['item'],r['arm']) for r in chosen}
        data=defaultdict(dict)
        for job,result in db.execute('select job,result from attempts where terminal and not probe'):
            a,i,j=json.loads(job)
            if (i,a) in selected:
                data[i,a][j]=mask(json.loads(result)['text'])
    ids={i for i,a in selected}
    with closing(sqlite3.connect((D.parent/'attempts.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        db.execute('pragma mmap_size=134217728')
        for s,r in db.execute('select start,result from attempts'):
            _,m,j,i=json.loads(s)['job']
            if i in ids and m=='gpt-6-luna' and r:
                b=json.loads(r)
                if not b['error']:
                    data[i,'original'][j]=mask(b['response_text'])
    blank=[]
    links=[]
    ordered=sorted(data,key=lambda x:key(['supplement',*x]))
    for n,(i,a) in enumerate(ordered,1):
        r=data[i,a]
        assert sorted(r)==list(range(20 if a=='original' else meta['freeze'][a]['k']))
        blank.append(dict(number=n,item=i,first=r[0],others=[r[j] for j in sorted(r) if j]))
        links.append(dict(number=n,item=i,condition=a))
    (RAW/'supplement.json').write_text(json.dumps(blank,indent=2))
    table(RAW/'supplement_key.csv',links)
    print(len(selected),'unique item-arm pairs and',len(ids),'historical comparisons')




def compare():
    from statistics import mean
    from evidence import LABELS,FIELDS
    from diagnostics import load,queue,K,ids
    from sensitivity import historical
    with closing(sqlite3.connect((PRIVATE/'phase2.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        validate(db)
        obs=load(db)
    lab=historical()['L']
    scores={(i,'original'):list(lab[j]) for j,i in enumerate(ids)}
    for a,k in K.items():
        scores.update({(i,a):[obs[a,t][i]['score'] for t in range(k)] for i in ids})
    decisions={}
    for c in ['original',*K]:
        for t in range(20 if c=='original' else K[c]):
            decisions[c,t]=queue({i:(11 if scores[i,c][t] is None else scores[i,c][t]) for i in ids})[1]
    base={(r['item'],r['condition']):r for r in read(PUBLIC/'mechanism.csv')}
    key={r['number']:(r['item'],r['condition']) for r in read(RAW/'supplement_key.csv')}
    for r in read(D/'tables/supplement_coding.csv'):
        i,c=key[r['number']]
        assert i.split(':')[0]==r['problem'] and (i,c) not in base
        base[i,c]={**{k:LABELS[v] for k,v in zip(FIELDS,r['codes'],strict=True)},'note':r['note']}
    raw=read(RAW/'audit_sample.csv')
    agg={(r['item'],r['policy']):float(r['credit']) for r in read(RAW/'items.csv')}
    results=[]
    for n,(i,c) in key.items():
        r=base[i,c]
        x=scores[i,c]
        p=[decisions[c,t][i] for t in range(len(x))]
        single,combined=('L1','L14') if c=='original' else (c+'1',c)
        assert abs(mean(p)-agg[i,single])<1e-10
        good=[v for v in x[1:] if v is not None]
        cats=' '.join(t['arm']+'_'+t['category'] for t in raw if t['item']==i and c in ('original',t['arm']))
        results.append(dict(sample=n,item=i,condition=c,categories=cats,
            **{k:r[k] for k in (*FIELDS,'note')},first_score=x[0],first_credit=p[0],
            other_count=len(x)-1,other_valid=len(good),other_min=min(good,default=None),
            other_max=max(good,default=None),other_mean=mean(good) if good else None,
            other_review=mean(p[1:]),single_rate=mean(p),matched_credit=agg[i,combined]))
    assert len(results)==39 and len(raw)==23
    table(PUBLIC/'supplementary.csv',results)


if __name__=='__main__':
    prepare()
    compare()
