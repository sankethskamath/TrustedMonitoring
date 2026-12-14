import importlib.util
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
import sys

import pytest
from tm import cohort, ledger, synthetic

spec=importlib.util.spec_from_file_location("luna_fallback",Path(__file__).parents[1]/"luna_fallback.py")
f=importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)


@pytest.fixture
def sim(tmp_path,monkeypatch):
    plan,req,jobs,_=cohort.build("toy",fixture=synthetic.fixture(),n=1,draws=4)
    state=SimpleNamespace(now=1,calls=[],errors={},waits=[],step=0,clients=[],bad_probe=False,
                          args=SimpleNamespace(workers=1,luna_usd=12,sol_usd=40,luna_tokens=1000000,
                                               check_lab=False))
    def invoke(provider,params):
        state.calls.append((provider,params))
        state.now+=state.step
        status=state.errors.get(len(state.calls))
        if status:
            return dict(error="InternalServerError",http_status=status,parse_ok=False,
                        parse_status="api_error",input_tokens=None,output_tokens=None,end=ledger.now())
        text="<score>0</score>"
        return dict(error=None,parse_ok=True,parse_status="ok",input_tokens=100,output_tokens=50,
                    non_reasoning_tokens=40,reasoning_tokens=10,cached_tokens=0,response_text=text,
                    score=0,finish_reason="stop",latency_s=1,end=ledger.now(),
                    served_model="wrong" if state.bad_probe else cohort.S if provider==f.SOL else cohort.L)
    monkeypatch.setattr(f,"client",lambda r:state.clients.append(r) or r)
    monkeypatch.setattr(f,"time",SimpleNamespace(monotonic=lambda:state.now,sleep=state.waits.append))
    monkeypatch.setattr(ledger,"invoke",invoke)
    probes={str(i):dict(next(iter(req.values()))[cohort.L],probe=i) for i in range(5)}
    monkeypatch.setattr(f,"pilot_requests",lambda p:probes)
    with closing(ledger.connect(tmp_path)) as db:
        state.build=lambda:f.Run(tmp_path,plan,jobs,req,state.args,db,fake=True)
        state.read=lambda:ledger.read(tmp_path,plan,jobs)
        state.db=db
        yield state


def test_lab_single_call(sim):
    sim.args.check_lab=True
    sim.args.workers=4
    assert sim.build().execute()=="lab check complete"
    assert sim.clients==[f.LAB] and len(sim.calls)==1
    assert len(sim.read()[1])==1
    sim.errors[2]=503
    with pytest.raises(f.Pause,match="check failed"):
        sim.build().execute()
    assert sim.clients==[f.LAB,f.LAB] and len(sim.calls)==2
    assert len(sim.read()[1])==1


def test_retries_switch_and_recover(sim):
    sim.errors=dict.fromkeys(range(1,5),503)
    sim.step=180
    run=sim.build()
    assert run.execute() is None
    assert sim.waits==[10,30,90]
    assert [r for r,p in sim.calls[:4]]==[f.LAB]*4
    assert len(run.probes)==5
    rows,done,dup=sim.read()
    assert len(rows)==54 and len(done)==50 and not dup
    assert f.route_of(done[0])==f.DIRECT
    assert sim.calls[0][1]==sim.calls[9][1]
    assert any(f.route_of(r)==f.LAB for r in done.values())
    assert run.personal==pytest.approx(sum(f.charge(r) for r in rows+run.probes if f.route_of(r)==f.DIRECT))
    assert run.used==sum((r["token_reserve"] if r["error"] else 150) for r in rows if f.route_of(r)==f.LAB)
    assert run.summary(None)["unknown_charges"]==4
    again=sim.build()
    assert again.personal==pytest.approx(run.personal)
    again.execute()
    assert len(sim.calls)==59


@pytest.mark.parametrize("status",[401,403,429])
def test_lab_denial_only(sim,status):
    sim.errors={1:status}
    run=sim.build()
    run.execute()
    assert len(run.probes)==5
    assert all(f.route_of(r)==(f.SOL if r["job"][1]==cohort.S else f.DIRECT) for r in sim.read()[1].values())


def test_probe_failure_and_resume(sim):
    sim.errors={1:401,4:429}
    with pytest.raises(f.Pause,match="preflight"):
        sim.build().execute()
    assert not sim.read()[1]
    sim.errors[5]=403
    r=sim.build()
    r.execute()
    assert len(r.probes)==6 and r.probes[2]["cost"] is None
    assert r.personal>=r.probes[2]["reserve"]


def test_wrong_model_blocks(sim):
    sim.errors={1:503,2:401}
    sim.bad_probe=True
    with pytest.raises(f.Pause,match="preflight"):
        sim.build().execute()
    assert not sim.read()[1]


def test_safety_and_caps(sim,monkeypatch):
    sim.args.workers=4
    sim.errors={1:401,2:401}
    monkeypatch.setattr(f,"PERSONAL",.00001)
    with pytest.raises(f.Pause,match="Personal Luna cap"):
        sim.build().execute()
    assert sim.clients==[f.LAB]
    with pytest.raises(f.Pause,match="Personal Luna cap"):
        sim.errors[3]=401
        sim.errors[4]=401
        sim.build().execute()
    assert f.DIRECT not in sim.clients


def test_durable_personal_reservation(sim):
    r=sim.build()
    params=f.pilot_requests(r.plan)["0"]
    with sim.db:
        _,row=r.reserve(f.DIRECT,"0",params,probe=True)
    resumed=sim.build()
    assert resumed.personal==row["reserve"]
    resumed.personal=10-row["reserve"]/2
    with pytest.raises(f.Pause,match="Personal Luna cap"):
        resumed.reserve(f.DIRECT,"0",params,probe=True)


def test_sol_quota_pauses_until_manual_resume(sim):
    run=sim.build()
    pos=next(i for i,j in enumerate(run.jobs) if j[1]==cohort.S)
    sim.errors={pos+1:429}
    with pytest.raises(f.Pause,match="manual resume"):
        run.execute()
    assert sim.calls[pos][0]==f.SOL and f.DIRECT not in sim.clients
    sim.build().execute()
    assert len(sim.read()[1])==50


def test_keys_are_separate(monkeypatch):
    monkeypatch.setitem(sys.modules,"openai",SimpleNamespace(OpenAI=lambda **kw:kw))
    monkeypatch.setattr(f.monitor,"read_key",lambda k:k)
    for route in (f.SOL,f.LAB,f.DIRECT):
        kwargs=f.client(route)
        assert kwargs["max_retries"]==0
        if route==f.LAB:
            assert kwargs["api_key"]=="LAB_API_KEY" and kwargs["base_url"]=="https://api.experientiallabs.ai/v1"
        else:
            assert kwargs["api_key"]=="OPENAI_API_KEY" and kwargs["base_url"]=="https://api.openai.com/v1"
