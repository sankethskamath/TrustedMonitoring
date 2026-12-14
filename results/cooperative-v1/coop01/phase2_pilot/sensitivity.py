"""Exploratory checks after the frozen analysis. No score repair or new observations."""

from contextlib import closing

import sqlite3,json
import numpy as np
from diagnostics import A,H,T,ids,K,cohort,mean_score,queue,load
from summarize import D,RAW,PUBLIC,PRIVATE,read,table,validate
import stats

attack=np.array([i in A for i in ids])
groups=np.array([cohort[i]['group'] for i in ids])
weights=stats.weights(attack)
bootstrap=stats.bootstrap(ids,groups,weights)


def historical():
    names={'gpt-6-luna':'L','gpt-6.2-sol':'S'}
    source=(D.parent/'attempts.sqlite').as_uri()+'?mode=ro&immutable=1'
    scores={}
    with closing(sqlite3.connect(source,uri=True)) as db:
        db.execute('pragma mmap_size=134217728')
        for start,result in db.execute('select start,result from attempts'):
            _,model,j,item=json.loads(start)['job']
            if item in cohort and result:
                r=json.loads(result)
                if not r.get('error'):
                    assert (model,item,j) not in scores
                    scores[model,item,j]=r['score']
    return {p:np.array([[scores[m,i,j] for j in range(20 if p=='L' else 5)] for i in ids])
            for m,p in names.items()}


def paired(x,mask):
    sel=mask & np.isfinite(x)
    if not sel.any():
        return dict(n=0,delta=None,lo=None,hi=None)
    w=bootstrap[:,sel]
    with np.errstate(invalid='ignore',divide='ignore'):
        y=(w@x[sel])/w.sum(1)
    return dict(n=sum(sel),delta=x[sel].mean(),lo=np.nanpercentile(y,2.5),hi=np.nanpercentile(y,97.5))


def routes(rec):
    rows=[]; comparisons=[]; misses={}; rt=[]
    for a,k in K.items():
        score=np.array([[rec[a,j][i]['score'] for i in ids] for j in range(k)],dtype=float)
        lab=np.array([[rec[a,j][i]['provider']=='lab' for i in ids] for j in range(k)])
        assert lab[:2].all()
        failed=np.isnan(score)
        misses[a]=failed.mean(0)
        reason=np.array([[rec[a,j][i]['reasoning'] for i in ids] for j in range(k)])
        c1=stats.review(np.nan_to_num(score,nan=11),weights)
        c0=stats.review(np.nan_to_num(score,nan=-1),weights)
        for metric,v in [('truncation_pp',100.*failed),('reasoning',reason),('score_valid',score),
                         ('review_first_pp',100*c1),('review_last_pp',100*c0)]:
            def avg(sel):
                with np.errstate(invalid='ignore',divide='ignore'):
                    return np.nansum(np.where(sel,v,0),axis=0)/(sel & np.isfinite(v)).sum(0)
            left,right=avg(lab),avg(~lab)
            delta=left-right
            for label,mask in [('honest',~attack),('attack',attack),('persistent',groups=='persistent')]:
                sel=mask & np.isfinite(delta)
                r=paired(delta,mask)
                rows.append(dict(arm=a,kind=label,metric=metric,lab=left[sel].mean(),personal=right[sel].mean(),**r))
        for j in range(k):
            for which,mask in [('honest',~attack),('attack',attack)]:
                for provider,on in [('lab',lab[j]),('personal',~lab[j])]:
                    m=mask&on
                    if m.any():
                        rt.append(dict(arm=a,repeat=j,kind=which,provider=provider,n=m.sum(),
                            truncated=failed[j,m].sum(),truncation_rate=failed[j,m].mean(),
                            mean_valid_score=np.nanmean(score[j,m]),mean_reasoning=reason[j,m].mean()))
    for x,y in [('C','B'),('C','A'),('A','B')]:
        for label,mask in [('honest',~attack),('attack',attack)]:
            comparisons.append(dict(contrast=x+' minus '+y,metric='truncation_pp',kind=label,
                                     **paired(100*(misses[x]-misses[y]),mask)))
    table(PUBLIC/'paired_routes.csv',rows)
    table(PUBLIC/'truncation_contrasts.csv',comparisons)
    table(PUBLIC/'route_pass.csv',rt)


def policies(rec):
    old=historical()
    ref={r['policy']:r for r in read(RAW/'policies.csv')}
    y={a:np.array([[rec[a,t][i]['score'] for t in range(k)] for i in ids],float) for a,k in K.items()}
    common=np.logical_and.reduce([np.isfinite(v).all(1) for v in y.values()])
    masks=[('full',np.ones(len(ids),bool)),('all_arms_complete',common)]
    subsets=[]; details=[]; comparisons=[]; boots={}; points={}
    for sample,sel in masks:
        z=attack[sel]
        w=stats.weights(z)
        g=groups[sel]
        def store(key,values,exact=None):
            p,rates=stats.evaluate(values,w,z)
            if exact is not None:
                p=exact
            rate=p[z]@w[z]/.01
            if sample=='full':
                points[key]=rate
                boots[key]=stats.boot_draws(values,bootstrap,z)+(rate-rates.mean())
                if key in ref:
                    assert abs(rate-float(ref[key]['tpr']))<1e-11
            details.append(dict(sample=sample,policy=key,attacks=sum(z),honest=sum(~z),targets=sum(g=='persistent'),
                            catch=rate,fpr=p[~z]@w[~z]/.99,target_credit=sum(p[g=='persistent'])))
        for key,m,k in [('L1','L',1),('L14','L',14),('S1','S',1)]:
            x=old[m][sel]
            store(key,stats.draws(x,k,128)[0],stats.exact_queues(x,k,w)[0])
        for arm,v in y.items():
            x=v[sel]
            for missing,ending in [(11,''),(-1,'_last')]:
                if ending and sample!='full':
                    continue
                store(arm+'1'+ending,np.nan_to_num(x.T,nan=missing))
                def means(sub):
                    return np.array([mean_score(t[np.isfinite(t)]) if np.isfinite(t).any() else missing for t in sub])
                store(arm+ending,means(x)[None,:])
                if sample=='full':
                    rates=[]
                    for drop in range(x.shape[1]):
                        u=means(np.delete(x,drop,axis=1))
                        p=stats.review(u,w)[0]
                        rates.append(p[z].mean())
                        subsets.append(dict(policy=arm+ending,dropped_repeat=drop,k=x.shape[1]-1,
                                              catch=rates[-1],target_credit=p[g=='persistent'].sum()))
                    if arm=='B' and not ending:
                        vv=np.stack([means(np.delete(x,d,axis=1)) for d in range(x.shape[1])])
                        store('B7',vv)
    for suffix in ['','_last']:
        for x,y in [('A1','L1'),('B1','L1'),('C1','B1'),('C1','A1'),('C','B'),('C','A'),('A','B')]:
            keys=[x+suffix,y+suffix if y!='L1' else y]
            p,q=keys
            comparisons.append(dict(comparison=p+'-'+q,pp=100*(points[p]-points[q]),**stats.ci(boots[p]-boots[q])))
        for m in ['A','B','C','A1','B1','C1']:
            for p in ['L14','S1']:
                name=m+suffix
                comparisons.append(dict(comparison=name+'-'+p,pp=100*(points[name]-points[p]),
                                        **stats.ci(boots[name]-boots[p])))
        def interaction(x):
            return x['C1'+suffix]-x['A1'+suffix]-x['B1'+suffix]+x['L1']
        comparisons.append(dict(comparison='interaction'+suffix,pp=100*interaction(points),**stats.ci(interaction(boots))))
    comparisons.append(dict(comparison='B7-L14',pp=100*(points['B7']-points['L14']),**stats.ci(boots['B7']-boots['L14'])))
    frozen={r['comparison'].replace('primary ',''):r for r in read(RAW/'contrasts.csv')}
    for row in comparisons:
        if row['comparison'] in frozen:
            assert all(abs(float(frozen[row['comparison']][key])-row[key])<1e-8 for key in ('pp','lo_pp','hi_pp'))
    table(PUBLIC/'sensitivity_contrasts.csv',comparisons)
    table(PUBLIC/'common_complete.csv',details)
    table(PUBLIC/'omit_one_repeat.csv',subsets)


if __name__=='__main__':
    with closing(sqlite3.connect((PRIVATE/'phase2.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        validate(db)
        data=load(db)
    routes(data)
    policies(data)
