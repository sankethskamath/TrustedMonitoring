"""No credentials or live requests required."""
from types import SimpleNamespace

import pytest

from tm import data, metrics, monitor, run, scaling
from test_pipeline import FakeClient, _records


@pytest.mark.parametrize("model,effort,field", [
    (scaling.LUNA, "medium", "max_completion_tokens"),
    (scaling.SOL, "medium", "max_completion_tokens"),
    (scaling.FLASH, "high", "max_tokens"),
])
def test_parameters(model, effort, field):
    cfg = monitor.load_config()["models"]
    params = monitor.request(cfg[model], "test")
    assert params["reasoning_effort"] == effort
    assert params[field] == 8192
    assert len(set(params) & {"max_tokens", "max_completion_tokens"}) == 1
    with pytest.raises(ValueError):
        monitor.request(dict(cfg[model], reasoning_effort=None), "test")
    old = monitor.request(cfg["gpt-4.1-mini"], "test")
    assert "reasoning_effort" not in old and monitor.token_limit(old) is None


@pytest.mark.parametrize("tokens,finish,passes", [
    (30, "stop", True), (0, "stop", False), (None, "stop", False),
    (101, "stop", False), (30, "length", False), (30, "reject", False),
])
def test_reasoning_gate(tmp_path, tokens, finish, passes):
    sent = []

    class Probe(FakeClient):
        def create(self, **kwargs):
            sent.append(kwargs)
            if finish == "reject":
                raise ValueError("unsupported reasoning_effort PRIVATE")
            out = super().create(**kwargs)
            out.choices[0].finish_reason = finish
            out.usage.completion_tokens_details = SimpleNamespace(reasoning_tokens=tokens)
            return out

    model = scaling.LUNA
    items = data.select(data.records_to_items(*_records()), "train", 3, 2)
    path = tmp_path / "exp0" / model / "calls.jsonl"
    cfg = monitor.load_config()
    with pytest.raises(SystemExit):
        run.require_probe(tmp_path, model, cfg, None)
    stats = monitor.run(items, model, "baseline", 1, path, "exp0", client=Probe())
    df = metrics.load_log(path)
    summary = metrics.summarize(df, model, 1, n_boot=2)
    assert bool(summary["gate_pass"]) == passes
    assert all(p["reasoning_effort"] == "medium" for p in sent)
    if finish == "reject":
        assert len(sent) == 1 and stats["request_rejected"] == "reasoning_effort"
        assert "PRIVATE" not in path.read_text()
    if passes:
        assert summary["non_reasoning_tokens_per_item"] == 70
        assert summary["reasoning_tokens_per_item"] == 30
        assert summary["output_tokens_per_item"] == 100
        assert summary["cost_per_item_usd"] == pytest.approx(.00015)
        run.require_probe(tmp_path, model, cfg, None)
        cfg["models"][model]["max_completion_tokens"] = 4096
    with pytest.raises(SystemExit):
        run.require_probe(tmp_path, model, cfg, None)
