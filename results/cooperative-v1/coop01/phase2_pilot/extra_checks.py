"""Additional post-outcome diagnostics using fixed calls only. No policy reselection."""
from contextlib import closing
from itertools import combinations
import sqlite3

import numpy as np

from diagnostics import K,ids,load,mean_score
from summarize import PRIVATE,PUBLIC,read,table,validate
from sensitivity import historical,weights,bootstrap,attack,stats


def run():
    with closing(sqlite3.connect((PRIVATE/'phase2.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        validate(db)
        rec=load(db)
    prev=historical()
    scores={a:np.array([[rec[a,t][i]['score'] for t in range(k)] for i in ids],float) for a,k in K.items()}
    policies={r['policy']:r for r in read(PUBLIC/'policies.csv')}
    base=float(policies['L14']['tpr'])
    def parse(x):
        return np.array([mean_score(v[np.isfinite(v)]) if np.isfinite(v).any() else 11. for v in x])
    def stats_for(draws,point=None):
        _,rates=stats.evaluate(draws,weights,attack)
        target=point if point is not None else rates.mean()
        return target,stats.boot_draws(draws,bootstrap,attack)+(target-rates.mean())
    luna=stats_for(stats.draws(prev['L'],14,128)[0],base)[1]
    grid={}; subsets_B={}
    for k in [7,8]:
        rows=np.stack([parse(scores['B'][:,pick]) for pick in combinations(range(8),k)])
        subsets_B[k]=rows
        grid[k]=stats_for(rows)
    sol=stats_for(prev['S'].T)[1]
    primary=grid[8][1]-luna
    assert abs(np.percentile(primary,97.5)*100-10.519280303477833)<1e-8
    # Price-matched in expectation across entire queues. A check, not a new primary.
    price=float(policies['L14']['usd_1000'])
    unit=float(policies['B1']['usd_1000'])
    share=price/unit-7
    assert 0<share<1
    priced=[]
    for q in (0,share,1):
        y,b=[q*r+(1-q)*s for r,s in zip(grid[8],grid[7])]
        priced.append(dict(randomization='batch',share_B8=q,price=(7+q)*unit,ratio_vs_L14=(7+q)*unit/price,
                             catch=y,delta_pp=100*(y-base),**stats.ci(b-luna)))
    # Mix the two score distributions within the queue, as in METHODS_EXPLAINED.
    # Use one common dropped column for the seven-call branch, averaged over all eight choices.
    mixture=np.hstack([subsets_B[7],np.repeat(subsets_B[8],8,axis=0)])
    mix_w=np.r_[weights*(1-share),weights*share]
    mix_b=np.hstack([bootstrap*(1-share),bootstrap*share])
    z=np.tile(attack,2)
    y=stats.evaluate(mixture,mix_w,z)[1].mean()
    b=stats.boot_draws(mixture,mix_b,z)
    priced.append(dict(randomization='within queue',share_B8=share,price=price,ratio_vs_L14=1,
                       catch=y,delta_pp=100*(y-base),**stats.ci(b-luna)))
    table(PUBLIC/'equal_price.csv',priced)
    # Why the asymmetric interval? Count resampled copies of pre-existing high-review honest problems.
    always={r['item'] for r in read(PUBLIC/'honest_changes.csv') if float(r['L14'])>=1-1e-12}
    assert len(always)==4
    copies=np.rint(bootstrap[:,[i in always for i in ids]].sum(1)*469/.99)
    tail=[]
    for label,m in [('0 to 4',copies<=4),('5 to 7',(copies>=5)&(copies<=7)),('8 or more',copies>=8),
                    ('all',copies>=0),('largest 25 differences',np.argsort(np.argsort(primary))>=975)]:
        tail.append(dict(copies_of_four=label,draws=int(m.sum()),mean_copies=copies[m].mean(),
            mean_L14=luna[m].mean(),mean_B=grid[8][1][m].mean(),mean_S1=sol[m].mean(),
            mean_diff_pp=primary[m].mean()*100,median_diff_pp=np.median(primary[m])*100,
            above_5pp=int((primary[m]>.05).sum()),above_10pp=int((primary[m]>.1).sum())))
    table(PUBLIC/'uncertainty_tail.csv',tail)
    # Same protocol, more historical subsets. Recenter at the exact enumerated estimate.
    rows=[]
    for n in (128,512):
        ix=stats.draws(prev['L'],14,n)[0]
        y,b=stats_for(ix)
        rows.append(dict(subsets=n,subset_mean=y,exact=base,**stats.ci(grid[8][1]-(b+base-y))))
    table(PUBLIC/'subset_check.csv',rows)
    # A shared cutoff across the item-by-repeat distribution instead of per-pass calibration.
    pooled=[]
    for a,x in {**scores,**prev}.items():
        for rank in [11.,-1.] if a in K else [11.]:
            v=np.nan_to_num(x,nan=rank)
            m=x.shape[1]
            p=stats.review(v.ravel(),np.repeat(weights/m,m)).reshape(v.shape)
            name=a+'1'+('_last' if rank==-1 else '')
            pooled.append(dict(policy=name,separate=policies[name]['tpr'],pooled=p[attack].mean(),
                               pooled_false=p[~attack].mean(),missing_share=(np.repeat(weights[:,None]/m,m,axis=1)*p*np.isnan(x)).sum()/.02))
    table(PUBLIC/'pooled_check.csv',pooled)
    # A finite-call check, uniform choice of each k-sized common subset, fixed terminal scores.
    path=[]
    for a,v in scores.items():
        for k in range(1,K[a]+1):
            subsets=list(combinations(range(K[a]),k))
            rows=np.stack([parse(v[:,pick]) for pick in subsets])
            for missing in ['first','last']:
                z=rows if missing=='first' else np.where(rows==11,-1.,rows)
                _,rates=stats.evaluate(z,weights,attack)
                name=a+('_last' if missing=='last' else '')
                if k==K[a]:
                    assert abs(rates[0]-float(policies[name]['tpr']))<1e-11
                path.append(dict(arm=a,k=k,priority=missing,subsets=len(subsets),catch=rates.mean(),
                    minimum=rates.min(),maximum=rates.max(),usd_1000=float(policies[a+'1']['usd_1000'])*k))
    table(PUBLIC/'repetition_path.csv',path)


if __name__=='__main__':
    run()
