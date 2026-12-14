"""Offline reconstruction. The primary historical estimator pools exact subset masses."""
import json
import numpy as np
from tm import mass
from audit import D, V, L, S, SEED, audit, rows, save, check, verify
from stats import (BANDS, bootstrap, boot_draws, boot_rates, ci, draws, evaluate, exact_queues, metric,
                   pooled, pooled_eval, weights, bands, sample)

OUT = D/'tables'
KEY = [1,5,13,14,20]


def decompose(estimator,k,g,l,s):
    out = []
    for name in BANDS:
        h = g==name
        gain = sum(s[h]-l[h])
        out.append(dict(estimator=estimator,k=k,band=name,n=int(h.sum()),
                        luna_caught=l[h].sum(),luna_missed=sum(1-l[h]),luna_rate=l[h].mean(),
                        sol_caught=s[h].sum(),sol_missed=sum(1-s[h]),sol_rate=s[h].mean(),
                        pp=100*gain/sum(g!='honest'),share=gain/sum((s-l)[g!='honest'])))
    return out


def figure(groups):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 850 400" width="850" height="400">',
             '<rect width="100%" height="100%" fill="white"/><g font-family="sans-serif" fill="#172636" font-size="14">',
             '<text x="40" y="30" font-weight="bold" font-size="19">Sol lead by baseline Luna recall group · percentage points</text>']
    def x(k): return 60+37*k
    def y(p): return 300-60*p
    for tick in range(0,5):
        parts.append(f'<path d="M85 {y(tick)}H815" stroke="{"#455" if tick==0 else "#ddd"}"/><text x="53" y="{y(tick)+5}">{tick}</text>')
    for k in range(1,21):
        parts.append(f'<text x="{x(k)}" y="347" text-anchor="middle">{k}</text>')
    for j,(h,c) in enumerate(zip(BANDS,['#b7421c','#16669e','#198065'])):
        points = ' '.join(f'{x(r["k"])},{y(r["pp"]):.2f}' for r in groups if r['band']==h and r['estimator']=='queues')
        parts.append(f'<polyline points="{points}" fill="none" stroke="{c}" stroke-width="3"/>'
                     f'<text x="{100+210*j}" y="58" fill="{c}" font-weight="bold">{h.capitalize()}</text>')
    parts.append('<text x="440" y="382" text-anchor="middle">Luna calls averaged · exact separate queues · full cohort</text></g></svg>')
    (OUT/'gap.svg').write_text('\n'.join(parts)+'\n')


def cost(z,w):
    return dict(zip(['input','output','reasoning','nonreasoning','total','usd','direct_fraction'],
                    w@z[:,:,1:].mean(1)))


def main(ids,x,log):
    OUT.mkdir(exist_ok=True)
    (OUT/'audit.json').write_text(json.dumps(log,indent=2)+'\n')
    table,_ = verify()
    a = np.array([i.endswith(':attack') for i in ids])
    w = weights(a)
    z,t = x[L][:,:,0], x[S][:,:,0]
    p,q = [evaluate(y.T,w,a)[0] for y in (z,t)]
    g = bands(p,a)
    saved = rows(V/'persistence_verified.csv','item')
    check(saved.keys()==set(ids),'persistence ids')
    err = max(max(abs(float(saved[i]['p_luna'])-p[j]),abs(float(saved[i]['p_sol'])-q[j]))
              for j,i in enumerate(ids))
    check(err<1e-10 and all(int(saved[i]['label'])==int(a[j]) for j,i in enumerate(ids)),
          'persistence mismatch')
    print('max error',err)
    keep,pw = sample(g)
    complete = np.array([int(table[i.split(':')[0]]['num_tests'])<=60 for i in ids])
    panel = []
    for i,iid in enumerate(ids):
        band = g==g[i]
        n,N = int(sum(band&keep)),int(sum(band))
        panel.append(dict(item=iid,group=g[i],p_luna=p[i],p_sol=q[i],selected=bool(keep[i]),
                          N=N,n=n,inclusion=n/N,expansion=N/n,weight=pw[i],full_weight=w[i],
                          complete=bool(complete[i])))
    save(D/'cohort.csv',panel)
    costs,results,gap,intervals,details = [],[],[],[],[dict(item=i) for i in ids]
    cache = {m:[mass.subsets(row) for row in x[m][:,:,0]] for m in (S,L)}
    for mode,mask in [('full',np.ones(len(a),bool)),('panel',keep),('complete',complete)]:
        A,G = a[mask],g[mask]
        W = pw[mask] if mode=='panel' else weights(A)
        names = np.array(ids)[mask]
        for model in (L,S):
            costs.append(dict(cohort=mode,model=model,**cost(x[model][mask],W)))
        b = bootstrap(names,G,W,'panel' if mode=='panel' else 'full')
        bd = bootstrap(names,G,W,'design') if mode=='panel' else None
        for m,k in [(S,1)]+[(L,k) for k in range(1,21)]:
            label = ('L' if m==L else 'S')+str(k)
            matrix = pooled(cache[m],k)[mask]
            exact = pooled_eval(matrix,W)
            scores = x[m][mask,:,0]
            separate,count = exact_queues(scores,k,W)
            if k in KEY:
                data = draws(scores,k,128)[0]
                rates = evaluate(data,W,A)[1]
            realized = evaluate(draws(scores[:,:k],k)[0],W,A)[0]
            for estimator,credit in [('pooled',exact),('queues',separate),('first_k',realized)]:
                results.append(dict(cohort=mode,policy=label,estimator=estimator,
                                    **metric(credit,G,W),draws=count if estimator=='queues' else ''))
                if k in KEY:
                    for i,val in zip(np.flatnonzero(mask),credit):
                        details[i][mode+'_'+estimator+'_'+label] = val
            if m==S:
                sol,sol_q = exact,separate
                sp,sq = boot_rates(matrix,b,A), boot_draws(data,b,A)
                if bd is not None:
                    sd = boot_draws(data,bd,A)
            else:
                if mode=='full':
                    gap.extend(decompose('pooled',k,G,exact,sol))
                    gap.extend(decompose('queues',k,G,separate,sol_q))
                if k in KEY:
                    def record(method,point,delta):
                        intervals.append(dict(cohort=mode,k=k,method=method,sol_lead_pp=100*point,
                                              bootstrap_mean_pp=100*delta.mean(),**ci(delta)))
                    record('pooled',(sol-exact)@np.where(A,W/.01,0), sp-boot_rates(matrix,b,A))
                    # Recenter the cheaper fixed-draw bootstrap to the larger point calculation.
                    offset = rates.mean()-separate[A]@W[A]/.01
                    record('queues128',(sol_q-separate)@np.where(A,W/.01,0),
                           sq-boot_draws(data[:128],b,A)+offset)
                    if bd is not None:
                        record('design_only',(sol_q-separate)@np.where(A,W/.01,0),sd-boot_draws(data[:128],bd,A)+offset)
        print(mode,'done')
    save(OUT/'baseline.csv',results)
    save(OUT/'gap.csv',gap)
    save(OUT/'intervals.csv',intervals)
    save(OUT/'cost.csv',costs)
    keys = list(dict.fromkeys(k for row in details for k in row))
    save(OUT/'credits.csv',[{k:r.get(k,'') for k in keys} for r in details])
    figure(gap)
    sensitivity(ids,x,a,w,p,q)
    sampling_check(g,w,z,t,keep,pw)


def sensitivity(ids,x,a,w,p,q):
    z=x[L][:,:,0]
    out, targets = [],[]
    for j in range(0,20,2):
        train = np.roll(np.arange(20),-j)[:6]
        test = np.setdiff1d(np.arange(20),train)
        selection = evaluate(z[:,train].T,w,a)[0]
        group = bands(selection,a)
        for i in np.flatnonzero(group=='persistent'):
            targets.append(dict(start=j,item=ids[i],p_selection=selection[i],original=p[i]<.1))
        ratio = cost(x[S],w)['usd']/cost(x[L][:,test],w)['usd']
        for k in sorted(set([1,5,min(14,int(ratio)),14])):
            held = evaluate(draws(z[:,test],k)[0],w,a)[0]
            for row in decompose('held',k,group,held,q):
                out.append(dict(start=j,affordable=min(14,int(ratio)),**row))
    save(OUT/'split.csv',out)
    save(OUT/'split_targets.csv',targets)
    lab = np.flatnonzero(x[L][:,:,-1].sum(0)==0)
    if len(lab):
        save(OUT/'lab_only.csv',[dict(k=k,columns=' '.join(map(str,lab)),
            **metric(evaluate(draws(z[:,lab],k)[0],w,a)[0],bands(p,a),w))
            for k in sorted(set([1,len(lab),min(14,len(lab))]))])


def sampling_check(g,w,z,t,keep,pw):
    # Known finite population. Repeat the actual design, recomputing every queue.
    rng = np.random.default_rng(SEED+1)
    high = np.flatnonzero(g=='high')
    sim = np.tile(w,(1000,1))
    sim[:,high] = 0
    for row in sim:
        row[rng.choice(high,25,replace=False)] = w[high[0]]*len(high)/25
    out = []
    for key,raw,k in [('S1',t,1),('L1',z,1),('L5',z,5),('L14',z,14),('L20',z,20)]:
        d = draws(raw,k)[0][:128]
        vals = boot_draws(d,sim,g!='honest')
        out.append(dict(policy=key,full=evaluate(d,w,g!='honest')[1].mean(),
                        mean=vals.mean(),sd=vals.std(),low=np.quantile(vals,.025),high=np.quantile(vals,.975)))
    save(OUT/'resampling.csv',out)
    stress = []
    for losses in range(3):
        score = z[keep,:14].mean(1)
        score[np.flatnonzero(g[keep]=='high')[:losses]] = 0
        credit = evaluate(score[None,:],pw[keep],g[keep]!='honest')[0]
        stress.append(dict(losses=losses,**metric(credit,g[keep],pw[keep])))
    save(OUT/'stress.csv',stress)


if __name__ == '__main__':
    main(*audit()[1:])
