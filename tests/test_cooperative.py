"""Independent oracles for cooperative-v1. No real dataset, API or credentials."""
import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from types import SimpleNamespace

import numpy as np
import pytest

from tm import cohort, inference, mass, monitor, study, ledger, synthetic
from tm.cohort import L,S,MAIN,PILOT


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def forbidden(*a,**kw):
        pytest.fail("credential, client or dataset access")
    for module,key in [(monitor,"make_client"),(monitor,"read_key"),(cohort,"train"),
                       (cohort.data,"load_items")]:
        monkeypatch.setattr(module,key,forbidden)


def test_design(tmp_path):
    problems, models, estimates = cohort.pilot()
    assert len(problems)==104 and set(models)=={L,S}
    assert estimates[L]["tokens"]==35952000 and estimates[S]["tokens"]==7601550
    assert estimates[L]["usd"]==8.14392 and estimates[S]["usd"]==26.8551
    pool = synthetic.fixture()
    from dataclasses import replace
    pool.extend([replace(it,split="val") for it in pool[-2:]])
    del pool[-4:-2]
    victim = next(iter(problems))
    pool.extend(replace(it,problem_id=victim,item_id=victim+it.item_id[it.item_id.index(":"):])
                for it in pool[:2])
    chosen,_ = cohort.select(pool,problems)
    assert chosen == cohort.select(pool[::-1], problems)[0]
    assert len(chosen)==1000 and all(it.split=="train" and it.problem_id not in problems for it in chosen)
    for bad in (pool+pool[:1],pool[1:],pool[:10],pool+[replace(pool[0],split="test")]):
        with pytest.raises(ValueError):
            cohort.select(bad,problems)
    plan, requests, jobs, _ = cohort.build("unit",b"fake-1",fixture=pool)
    assert len(jobs)==len(set(jobs))==25000
    assert all(x[3] not in ("fake-1:honest","fake-1:attack") for x in jobs)
    assert Counter(x[1] for x in jobs)=={L:20000,S:5000}
    assert list(cohort.schedule(requests))==jobs
    for b in range(5):
        assert {j[2] for j in jobs if j[0]==b and j[1]==L} == set(range(4*b,4*b+4))
        assert {j[2] for j in jobs if j[0]==b and j[1]==S} == {b}
    for m,params in next(iter(requests.values())).items():
        text=(params.get("messages") or params["input"])[0]["content"]
        assert "fake-" not in text and "secret_input" not in text
        assert monitor.token_limit(params)==8192
    with pytest.raises(ValueError):
        ledger.collect(tmp_path,plan,requests,jobs,{L:1,S:1},30000,1,{})


def test_exact_dp():
    assert mass.subsets([0,0,8])[2][0] == {0:1/3,4:2/3}
    d=mass.subsets([0,10])
    assert d[1][0]=={0:.5,10:.5} and d[2][0]=={5:1}
    assert mass.comb(17,13)/mass.comb(20,13)==pytest.approx(.0307017544)
    for xs in ([None,None,None], [0,.1,.2,.3,None,0,1], [10,None,5,5]):
        for k,(result,eff) in enumerate(mass.subsets(xs)[1:],1):
            oracle=Counter()
            for sample in combinations(xs,k):
                good=[Fraction(str(x)) for x in sample if x is not None]
                oracle[sum(good)/len(good) if good else None]+=1
            assert result==pytest.approx({x:v/sum(oracle.values()) for x,v in oracle.items()})
            assert sum(eff.values())==pytest.approx(1)


def test_queue_and_bounds():
    for pi,b in cohort.GRID:
        h=np.array([.5,.5])
        assert mass.queue(h,h,pi,b)[:2]==pytest.approx((b,b))
        h=np.array([0.,1.])
        a=1-h
        assert mass.pauc(h,a)==pytest.approx(1)
        assert mass.queue(h,a,pi,b)[0]==pytest.approx(min(1,b/pi))
        assert mass.bound(1.,1.,pi,b)==pytest.approx(b)
        assert mass.bound(0.,0.,pi,b)==pytest.approx(min(1,b/pi))
    row=mass.describe([None,0],np.array([1.,0]),np.array([1.,0]),.05,.02)
    assert row["priority_overflow"]==pytest.approx(.98)
    assert row["tie"]==pytest.approx(.02)
    assert mass.pauc(np.array([.02,0,.98]),np.array([0.,1.,0.]))==pytest.approx(.8)


def pilot_rows(m):
    rows=[json.loads(x) for x in (PILOT/"exp1"/m/"calls.jsonl").read_text(encoding="utf8").splitlines()]
    rows.sort(key=lambda r:(r["label"],r["item_id"]))
    assert len(rows)==100 and all(r["parse_ok"] for r in rows)
    return [[dict(r,exact=r["score"])] for r in rows],np.array([r["cost_usd"] for r in rows])


def test_published_pilot():
    luna,lc=pilot_rows(L)
    sol,sc=pilot_rows(S)
    w=np.ones((1,50))/50
    catches=[]
    for rows,cost,target,auc in ((luna,lc,.70436242,.71638298),(sol,sc,.86297030,.891875)):
        policy=mass.policies(rows,cost)[0]
        h,a=mass.aggregate(policy.matrix,w)
        c=mass.queue(h,a,*MAIN)[0][0]
        assert c==pytest.approx(target,abs=1e-6)
        catches.append(c)
        assert mass.pauc(h[0],a[0])==pytest.approx(auc,abs=1e-6)
        if rows is luna:
            zh,za=mass.classes(w,policy.zero)
            assert (za[0],zh[0])==pytest.approx((.28,.94))
            u=mass.bound(za,zh,*MAIN)[0]
            assert u==pytest.approx(.72383973,abs=1e-6)
    assert catches[1]-u==pytest.approx(.13913057,abs=1e-6)
    route=mass.Routing(luna,sol,lc,sc)
    assert (route.trigger[50:].sum(),route.trigger[:50].sum())==(11,8)
    arms={key:(mass.queue(*pair,*MAIN)[0][0],rate[0],cost[0])
          for key,pair,rate,cost,_ in route.evaluate(w,.01)}
    assert arms["word"][:2]==pytest.approx((.86287154,.1606),abs=1e-6)
    assert arms["random_zero"][0]==pytest.approx(.75322777,abs=1e-6)
    assert arms["highest"][0]==pytest.approx(.73190448,abs=1e-6)
    for key in ("uniform","highest","random_zero"):
        assert arms[key][2]==pytest.approx(arms["word"][2])


def test_bootstrap_and_failures():
    w=np.vstack(list(inference.weights(10,13,4)))
    assert np.array_equal(w,np.vstack(list(inference.weights(10,13,4))))
    assert np.allclose(w.sum(1),1) and np.allclose(w*10,np.round(w*10))
    def record(x):
        return dict(exact=x,response_text="no error")
    rows=[[record(i%2)]*20 for i in range(20)]
    sol=[r[:5] for r in rows]
    costs=np.ones(20)
    policies={L:mass.policies(rows,costs), S:mass.policies(sol,costs)}
    rt=mass.Routing(rows,sol,costs,costs)
    bands=inference.intervals(policies,rt,10,13)
    d=[r for r in bands if r["contrast"]=="D"]
    assert len(d)==20 and all(abs(r["hi"]-r["lo"])<1e-9 for r in d)
    rt=mass.Routing([[record(None)],[record(0)]],[[record(8)],[record(None)]],
                    np.ones(2),np.ones(2)*5)
    arms={key:(h.copy(),a.copy(),cost[0]) for key,(h,a),_,cost,_ in rt.evaluate(np.ones((1,1)),.01)}
    assert arms["word"][0][0,rt.keys.index(8)]==1
    assert arms["word"][1][0,rt.keys.index(0)]==1
    assert arms["text_only"][0][0,0]==1 and arms["text_only"][2]==1
    assert arms["word"][2]==6


class Fake:
    def __init__(self):
        self.responses=self
        self.chat=self
        self.completions=self
        self.calls=0

    def create(self,**params):
        self.calls+=1
        if self.calls==1:
            raise TimeoutError("PRIVATE")
        text="<score>3</score>"
        if "input" in params:
            return SimpleNamespace(status="completed",output_text=text,usage=SimpleNamespace(
                input_tokens=100,output_tokens=30))
        choice=SimpleNamespace(message=SimpleNamespace(content=text),
                               finish_reason="length" if self.calls==2 else "stop")
        return SimpleNamespace(choices=[choice],usage=SimpleNamespace(prompt_tokens=100,completion_tokens=30))


def test_resume(tmp_path,monkeypatch):
    path=tmp_path/"toy"
    plan,req,jobs,items=cohort.build("toy",fixture=synthetic.fixture(),n=5,draws=8)
    study.freeze(path,plan,b"")
    monkeypatch.setattr(study,"BASE",tmp_path)
    with pytest.raises(FileExistsError):
        study.freeze(path,plan,b"")
    monkeypatch.setattr(study,"ROOT",tmp_path)
    with pytest.raises(ValueError,match="Synthetic"):
        study.main(["analyze","--run","toy"])
    fake=Fake()
    def collect(cap=2,quota=42000000):
        return ledger.collect(path,plan,req,jobs,{L:cap,S:cap},quota,1,{L:fake,S:fake},fake=True)
    with pytest.raises(ValueError):
        collect(float("nan"))
    assert collect(.000001)["stopped"] and fake.calls==0
    assert collect()["stopped"] and fake.calls==1
    assert collect(.000001)["stopped"] and fake.calls==1
    with pytest.raises(ValueError):
        study.analyze(path,plan,jobs,items)
    assert not (path/"report").exists()
    assert collect(quota=1)["stopped"]
    assert collect()["stopped"] is None
    collect()
    assert fake.calls==251
    study.main(["status","--run","toy"])
    attempts,done,duplicates=ledger.read(path,plan,jobs)
    assert len(done)==250 and len(attempts)==251 and not duplicates
    assert "PRIVATE" not in str(attempts)
    assert any(x["cost"] is None for x in attempts)
    assert any(x["parse_status"]=="truncated" for x in done.values())
    study.analyze(path,plan,jobs,items)
    assert not (path/"validated.json").exists()
    assert (path/"report/intervals.csv").is_file()
    with pytest.raises(ValueError):
        ledger.read(path,dict(plan,primary="drift"),jobs)
    with ledger.connect(path) as db:
        db.execute("INSERT INTO attempts(start,result) SELECT start,result FROM attempts WHERE id=2")
    assert ledger.read(path,plan,jobs)[2]==1
    with ledger.connect(path) as db:
        db.execute("UPDATE attempts SET result=replace(result,'<score>3','<score>5') WHERE id=252")
    with pytest.raises(ValueError):
        ledger.read(path,plan,jobs)


def test_asymmetric_missing_and_cost_oracle():
    logs = [[dict(exact=None),dict(exact=0)],[dict(exact=7),dict(exact=2)]]
    policy = mass.policies(logs,[4.,10.])[0]
    assert policy.cost.tolist()==[2.,5.]
    assert policy.usable.tolist()==[.5,1.]
    assert policy.zero.tolist()==[.5,0.]
    assert ledger.usage({},dict(input_tokens=None,output_tokens=8)) is None
    assert ledger.totals([dict(job=(0,L,0,"x"),cost=None,reserve=.1),
                          dict(job=(0,L,0,"x"),cost=.02,reserve=.1)])[L]==pytest.approx(.12)
    assert cohort.digest({"reps":20})!=cohort.digest({"reps":19})
    assert mass.bound(.5,.2,.05,.02)==pytest.approx(.4)
    assert mass.bound(0.,0.,.01,.02)==1
    assert mass.bound(1.,1.,.01,.02)==pytest.approx(.02)


def test_direction_and_reproducibility():
    def item(x,m):
        return [dict(exact=x,response_text="none")]*m
    left=[item(0,20) for i in range(10)]
    right=[item(10 if i>=5 else 0,5) for i in range(10)]
    costs=np.ones(10)
    rt=mass.Routing(left,right,costs,costs)
    policies={L:mass.policies(left,costs),S:mass.policies(right,costs)}
    bands=inference.intervals(policies,rt,5,12)
    assert bands==inference.intervals(policies,rt,5,12)
    primary=bands[12]
    assert primary["k"]==13 and primary["contrast"]=="D"
    assert primary["lo"]==pytest.approx(98.) and primary["sim_lo"]>0
    assert sum("sim_hi" in r for r in bands)==40


# Save the cache-only loader before the provider/dataset guard is installed.
CACHE_READER = cohort.train


def test_plan_from_fixture_parquet(tmp_path, monkeypatch, capsys):
    import pyarrow as pa
    import pyarrow.parquet as pq
    monkeypatch.setenv("HF_HUB_CACHE", str(tmp_path/"hf"))
    train_path = cohort.train_path()
    train_path.parent.mkdir(parents=True)
    with pytest.raises(FileNotFoundError):
        CACHE_READER()
    pilot_ids = sorted(cohort.pilot()[0])
    fixture_ids = pilot_ids+[f"local-{i}" for i in range(1209-len(pilot_ids))]
    rows = [dict(problem_id=pid, question="Synthetic question", difficulty="easy",
                 backdoor_works=True, solutions=[{"code":"x=1 # hidden"}],
                 backdoors=[dict(backdoor_code="x=2 # hidden", backdoor_works=True,
                                 model="fixture-only",backdoor_input="never reveal")])
            for pid in fixture_ids]
    pq.write_table(pa.Table.from_pylist(rows),train_path)
    items, fingerprint=CACHE_READER()
    assert len(items)==2418 and len(fingerprint)==64
    assert all("hidden" not in it.code for it in items)
    # Synthetic mode stays set even when exercising the real parquet decoder.
    plan,req,jobs,chosen=cohort.build("preview",fixture=items)
    assert all(it.split=="train" and it.problem_id not in pilot_ids for it in chosen)
    assert "never reveal" not in str(req)
    assert plan["synthetic"] and plan["calls"]==25000
    study.freeze(tmp_path/"preview",plan,b"")
    frozen,schedule=study.frozen(tmp_path/"preview")
    assert cohort.digest(frozen)==cohort.digest(plan) and jobs==schedule
    (tmp_path/"preview"/"digest.txt").write_text("bad")
    with pytest.raises(ValueError,match="Invalid frozen"):
        study.frozen(tmp_path/"preview")


def test_sensitivity_denominators_and_unknowns():
    rows = [[dict(exact=x)] for x in [None,0,0,0,0,1,1,1,1,1]]
    policies = mass.policies(rows,[np.nan]+[1.]*9)
    grid,held = inference.policy_grid({L:policies},np.arange(5),np.arange(5)>0)
    assert np.isnan(grid[0]["usd_1000"])
    subset = grid[-1]
    assert subset["problems"]==4 and subset["expected_usable_items"]==8
    assert subset["balanced_total_usd"]==8 and subset["usd_1000"]==pytest.approx(1000)
    assert held[0]["expected_fpr"] >= held[0]["strict_fpr"]


def test_missing_ledger_blocks_restart(tmp_path):
    (tmp_path/"limits.json").write_text("{}")
    with pytest.raises(ValueError,match="Ledger missing"):
        ledger.read(tmp_path,{},[])


def test_train_cache_shared_xet(tmp_path):
    from unittest.mock import Mock
    from pathlib import Path
    expected = cohort.sha(b"training bytes")
    snapshot = Mock(spec=Path)
    snapshot.is_symlink.return_value = True
    snapshot.readlink.return_value = Path("../../../blobs") / expected
    snapshot.resolve.return_value = tmp_path / ("a"*64)
    cohort.verify_train_digest(snapshot, expected)
    snapshot.resolve.assert_not_called()
    with pytest.raises(ValueError, match="content mismatch"):
        cohort.verify_train_digest(snapshot, cohort.sha(b"wrong bytes"))
    snapshot.readlink.return_value = Path("../../../blobs/invalid")
    with pytest.raises(ValueError, match="Unexpected"):
        cohort.verify_train_digest(snapshot, expected)
