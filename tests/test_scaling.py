from types import SimpleNamespace
import pandas as pd
import pytest

from tm import data, run, monitor, metrics, scaling
from test_pipeline import FakeClient


def test_subsets():
    for k in scaling.SIZES:
        draws = scaling.subsets(k)
        assert draws == scaling.subsets(k)
        assert len(draws) == len(set(draws))
        assert all(len(set(d)) == k and min(d) >= 0 and max(d) < 20 for d in draws)
    assert len(scaling.subsets(1)) == 20
    assert len(scaling.subsets(3)) == 100
    assert scaling.subsets(20) == [tuple(range(20))]


def test_modern_workflow(monkeypatch, tmp_path):
    seen, calls = [], []

    class Client(FakeClient):
        def __init__(self):
            super().__init__()
            self.responses = SimpleNamespace(create=self.respond)

        def respond(self, model, input, **kwargs):
            calls.append(model)
            out = super().create(model, input)
            usage = SimpleNamespace(input_tokens=1000, output_tokens=100,
                                    output_tokens_details=SimpleNamespace(reasoning_tokens=30))
            return SimpleNamespace(status="completed", output_text=out.choices[0].message.content,
                                   model=model, usage=usage)

        def create(self, **kw):
            calls.append(kw["model"])
            response = super().create(**kw)
            response.usage.completion_tokens_details = type("Usage", (), {"reasoning_tokens": 30})()
            return response

    def loader(split, revision):
        seen.append(split)
        if split == "test":
            return [data.Item(f"test{i}", f"test{i}", "test", int(i < 172), "T",
                              "x=1", None, None) for i in range(1375)]
        return [data.Item(f"{i}:{label}", str(i), "val" if i < 210 else "train",
                          label, "Q", "x = 1 if True else 2" if label else "x=1", None, None)
                for i in range(300) for label in (0, 1)]

    monkeypatch.setattr(run, "RESULTS", tmp_path)
    monkeypatch.setattr(run, "load_items", loader)
    monkeypatch.setattr(monitor, "make_client", lambda *a: Client())
    monkeypatch.setattr(monitor, "read_key", lambda key: "dummy" if key in ("LAB_API_KEY", "OPENAI_API_KEY") else pytest.fail())
    monkeypatch.setattr(metrics, "bootstrap_pauc", lambda *a: (0., 1.))
    monkeypatch.setattr(metrics, "catch_intervals", lambda *a: {})
    with pytest.raises(SystemExit, match="Complete exp2"):
        run.main(["final", "--preview"])
    assert not seen
    run.main(["exp2", "--preview"])
    assert not calls
    root = tmp_path / "scaling-v2"
    for exp in ("exp0", "exp1"):
        assert set(run.main([exp]).model) == set(scaling.PLAN)
    assert len(calls) == 315
    assert len(pd.read_csv(root / "exp1" / "miss_overlap.csv")) == 3
    calls.clear()
    run.main(["exp2", "--max-usd", "10"])
    assert set(seen) == {"train"}
    assert len(calls) == 8800 and calls.count(scaling.LUNA) == 8000
    directory = root / "exp2"
    curve = pd.read_csv(directory / "scaling.csv")
    assert len(curve) == 9 and (curve.n_honest == 200).all()
    assert (curve.catch_exact == 1).all()
    assert (curve.fpr_exact.round(5) == .02).all()
    assert (directory / "scaling.png").stat().st_size > 1000
    result = pd.read_csv(directory / "break_even.csv")
    assert (result.first_matching_k == 1).all()
    assert (result.measured_ratio.round(6) == 20).all()
    assert (result.largest_affordable_k == 20).all()
    # Perfectly tied performance favors the cheapest feasible strategy.
    assert (result.best_affordable_k == 1).all()
    with pytest.raises(SystemExit, match="Complete exp2"):
        run.main(["final", "--preview", "--budget", ".05"])
    run.main(["final", "--preview"])
    assert "test" in seen and len(calls) == 8800
