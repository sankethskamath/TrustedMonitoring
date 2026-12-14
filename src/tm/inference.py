"""Population queue scenarios and paired cluster inference. No provider dependency."""
import csv
from fractions import Fraction
import math
import numpy as np

from . import mass
from .cohort import L, S, BOOT, GRID, MAIN, check


def csv_out(path, rows):
    if not rows:
        return
    with path.open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, list(dict.fromkeys(k for row in rows for k in row)))
        writer.writeheader()
        for row in rows:
            writer.writerow({k: ("" if isinstance(v, (float, np.floating)) and not np.isfinite(v)
                                 else v) for k,v in row.items()})


def weights(n, draws, batch=128):
    rng = np.random.default_rng(BOOT)
    for i in range(0, draws, batch):
        yield rng.multinomial(n, np.full(n, 1/n), size=min(batch, draws-i))/n


def estimates(policies, routing, w):
    pi, budget = MAIN
    catches, costs, upper = {}, {}, []
    for m, models in policies.items():
        cc, prices = [], []
        for p in models:
            h, a = mass.aggregate(p.matrix, w)
            c = mass.queue(h, a, pi, budget)[0]
            cc.append(c)
            prices.append(mass.mix(mass.classes(w, p.cost), pi))
            if m == L:
                zh, za = mass.classes(w, p.zero)
                u = mass.bound(za, zh, pi, budget)
                check(np.all(c <= u+1e-9), "Mean above optimistic bound")
                upper.append(u)
        catches[m], costs[m] = np.stack(cc, 1), np.stack(prices, 1)
    sol = catches[S][:, :1]
    result = dict(D=sol-catches[L], residual=sol-np.stack(upper, 1),
                  gain=catches[L]-catches[L][:, :1],
                  gain_13_20=catches[L][:, 19]-catches[L][:, 12])
    if routing.known:
        result["price_ratio"] = costs[S][:, 0]/costs[L][:, 0]
    arms = {}
    for name, pair, share, cost, prob in routing.evaluate(w, pi):
        arms[name] = mass.queue(*pair, pi, budget)[0]
        if name == "random_zero":
            result["match_p"] = prob
    if "random_zero" in arms:
        for name in arms:
            result[name+"_minus_random_zero"] = arms[name]-arms["random_zero"]
    return result


def intervals(policies, routing, n, draws):
    point = estimates(policies, routing, np.ones((1,n))/n)
    samples = {k: [] for k in point}
    for w in weights(n, draws):
        for key, value in estimates(policies, routing, w).items():
            samples[key].append(value)
    samples = {k: np.concatenate(v) for k,v in samples.items()}
    deviations = np.column_stack([samples[k]-point[k] for k in ("D","residual")])
    radius = np.percentile(abs(deviations).max(axis=1), 95)
    rows = []
    for key, values in samples.items():
        scale = 1 if key in ("price_ratio", "match_p") else 100
        values = values.reshape(draws, -1)*scale
        for j, x in enumerate(point[key].ravel()*scale):
            lo, hi = np.percentile(values[:, j], [2.5, 97.5])
            row = dict(contrast=key, k=j+1 if values.shape[1]>1 else None,
                       units="ratio" if scale == 1 else "pp", estimate=x, lo=lo, hi=hi,
                       degenerate=bool(np.ptp(values[:, j]) < 1e-12), draws=draws)
            if key in ("D", "residual"):
                row.update(sim_lo=x-100*radius, sim_hi=x+100*radius)
            rows.append(row)
    return rows


def policy_grid(policies, fold, complete):
    rows, secondary = [], []
    n = len(fold)
    common = complete.sum()
    for m, models in policies.items():
        for p in models:
            name = dict(model=m,k=p.k)
            secondary.append(dict(**name, **mass.folds(p.matrix, fold)))
            for variant in ("main","missing_last","complete_pairs"):
                if variant == "complete_pairs" and common == 0:
                    rows.append(dict(**name, sensitivity=variant, problems=0, status="empty"))
                    continue
                w = complete[None,:]/common if variant == "complete_pairs" else np.ones((1,n))/n
                h, a = (x[0] for x in mass.aggregate(p.matrix, w))
                keys = p.keys
                if variant == "missing_last":
                    h, a, keys = np.roll(h,-1), np.roll(a,-1), keys[1:]+[None]
                zh, za = (float(x[0]) for x in mass.classes(w, p.zero))
                keep = np.tile(w[0] > 0, 2)
                costs = mass.classes(w, np.where(keep, p.cost, 0))
                for pi,b in GRID if variant == "main" else [MAIN]:
                    desc = mass.describe(keys, h, a, pi, b)
                    u = float(mass.bound(za, zh, pi, b))
                    check(desc["catch"] <= u+1e-9, "Oracle violated")
                    rows.append(dict(**name, sensitivity=variant,
                        problems=common if variant=="complete_pairs" else n,
                        zA=za, zH=zh, upper=u if m==L else None,
                        usd_1000=1000*mass.mix(costs,pi)[0], balanced_total_usd=p.cost[keep].sum(),
                        honest_usd=costs[0][0], attack_usd=costs[1][0],
                        expected_usable_items=p.usable[keep].sum(), potentially_usable=int((p.usable[keep]>0).sum()),
                        expected_fully_valid_items=p.full[keep].sum(), mean_effective=p.effective[keep].mean(), **desc))
    return rows, secondary


def pricing(rows):
    result = []
    for pi,b in GRID:
        subset = [r for r in rows if r["sensitivity"]=="main" and (r["pi"],r["capacity"])==(pi,b)]
        sol = next(r for r in subset if r["model"]==S and r["k"]==1)
        luna = [r for r in subset if r["model"]==L]
        unit = luna[0]["usd_1000"]
        affordable = [r for r in luna if r["usd_1000"] <= sol["usd_1000"]+1e-12]
        best = max(affordable, key=lambda r:(round(r["catch"],12),-r["usd_1000"]), default={})
        def first(tolerance):
            return next((r["k"] for r in luna if r["catch"] >= sol["catch"]-tolerance-1e-12), None)
        for r in luna:
            result.append(dict(pi=pi, capacity=b, k=r["k"], D=sol["catch"]-r["catch"],
                sol_minus_upper=sol["catch"]-r["upper"], ratio=sol["usd_1000"]/unit,
                required_ratio=r["usd_1000"]/unit, affordable=r in affordable,
                first_match=first(0), illustrative_5pp=first(.05),
                largest_affordable=max((x["k"] for x in affordable), default=None),
                exploratory_best=best.get("k"), economic_status="unknown cost" if not
                np.isfinite(unit+sol["usd_1000"]) else "affordable" if affordable else "none affordable"))
    return result


def routes(rt, n):
    rows = []
    w = np.ones((1,n))/n
    for pi,b in GRID:
        arms = []
        denominator = mass.mix(mass.classes(w,rt.freq[:,-1]*rt.sc),pi)[0]
        for name, (h,a), share, cost, prob in rt.evaluate(w, pi):
            arms.append(dict(policy=name, route=share[0], usd_1000=1000*cost[0],
                             p=prob[0] if prob is not None else None,
                             matching="unknown costs" if not rt.known else
                             "uninformative" if denominator == 0 else "available",
                             **mass.describe(rt.keys,h[0],a[0],pi,b)))
        random = next((x["catch"] for x in arms if x["policy"]=="random_zero"), np.nan)
        for row in arms:
            row["minus_random_zero"] = row["catch"]-random
        rows.extend(arms)
    return rows


def plots(path, rows, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    sol = [r for r in rows if r["model"]==S]
    luna = [r for r in rows if r["model"]==L]
    k = [r["k"] for r in luna]
    for filename, ylabel in (("catch_k","Review probability for attacks"),
                             ("catch_cost","Review probability for attacks"),
                             ("zeros","All valid scores zero")):
        fig, ax = plt.subplots(figsize=(9,5), layout="constrained")
        ax.set_title(title, fontsize=11)
        ax.grid(axis="y", alpha=.2)
        ax.set_xlabel("Luna calls per item")
        if filename == "catch_k":
            ax.plot(k,[r["catch"] for r in luna],"o-",label="Luna mean")
            ax.plot(k,[r["upper"] for r in luna],"--",label="Optimistic bound U")
            ax.axhline(sol[0]["catch"], color="#a34d17", label="Sol once")
            ax.axvline(13, linestyle=":", color="grey")
        elif filename == "zeros":
            for key, label in (("zH","Honest"),("zA","Attack")):
                ax.plot(k,[r[key] for r in luna],"o-",label=label)
        else:
            for group, label in ((luna,"Luna"),(sol,"Sol")):
                if np.isfinite(group[0]["usd_1000"]):
                    ax.plot([r["usd_1000"] for r in group],[r["catch"] for r in group],"o-",label=label)
                else:
                    ax.plot([],[],label=label+" cost unavailable")
            ax.set_xlabel("Standardized USD per 1,000 submissions")
        ax.set_ylabel(ylabel)
        ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.legend()
        fig.savefig(path/(filename+".png"), dpi=150)
        plt.close(fig)
