"""Descriptive checks on homogeneous passes and sibling differences. Offline only."""
from contextlib import closing
from itertools import combinations
import sqlite3
import numpy as np
from summarize import PRIVATE,PUBLIC,read,table,validate
from diagnostics import ids,K,load,mean_score
from sensitivity import stats,bootstrap,weights,attack,historical,paired


def compare(rec):
    groups=[]
    results=[]
    timing=[]
    def record(a,provider,passes,priority,k,v):
        p,rates=stats.evaluate(v,weights,attack)
        groups.append(dict(arm=a,provider=provider,passes=' '.join(map(str,passes)),priority=priority,
                       k=k,subsets=len(v),catch=rates.mean(),minimum=rates.min(),maximum=rates.max(),
                       false=p[~attack].mean()))
    old=historical()['L']
    record('L','lab',range(18),'first',1,old[:,:18].T)
    index={i:j for j,i in enumerate(ids)}
    other=np.array([index[i.replace(':attack',':honest')] for i in ids])
    assert len(set(other))==469
    for a,k in K.items():
        y=np.array([[rec[a,t][i]['score'] for t in range(k)] for i in ids],float)
        reason=np.array([[rec[a,t][i]['reasoning'] for t in range(k)] for i in ids])
        lab=np.array([[rec[a,t][i]['provider']=='lab' for t in range(k)] for i in ids])
        m=100.*np.isnan(y)
        for metric,x in [('truncation_pp',m),('reasoning',reason)]:
            r=x.mean(1)
            results.append(dict(arm=a,metric=metric,honest=r[other][attack].mean(),attack=r[attack].mean(),
                            **paired(r[other]-r,attack)))
            # Third pass only. Subtract each item's mean on the two common lab passes.
            change=x[:,2]-x[:,:2].mean(1)
            for name,z in [('attack',attack),('honest',~attack)]:
                def estimate(is_lab):
                    b=bootstrap[:,z & (lab[:,2]==is_lab)]
                    v=change[z & (lab[:,2]==is_lab)]
                    return v.mean(),(b@v)/b.sum(1)
                left,f=estimate(True)
                right,g=estimate(False)
                timing.append(dict(arm=a,kind=name,metric=metric,lab_change=left,personal_change=right,
                    difference=left-right,lo=np.percentile(f-g,2.5),hi=np.percentile(f-g,97.5)))
        for provider,passes in [('lab',np.where(lab.all(0))[0]),('personal',np.where((~lab).all(0))[0])]:
            if not len(passes):
                continue
            for priority,sentinel in [('first',11.),('last',-1.)]:
                record(a,provider,passes,priority,1,np.nan_to_num(y[:,passes].T,nan=sentinel))
                v=[]
                for pair in combinations(passes,2):
                    v.append([mean_score(row[np.isfinite(row)]) if np.isfinite(row).any() else sentinel
                              for row in y[:,pair]])
                record(a,provider,passes,priority,2,np.asarray(v))
    table(PUBLIC/'homogeneous_passes.csv',groups)
    table(PUBLIC/'sibling_comparison.csv',results)
    table(PUBLIC/'transition.csv',timing)


if __name__=='__main__':
    with closing(sqlite3.connect((PRIVATE/'phase2.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        validate(db)
        rec=load(db)
    compare(rec)
