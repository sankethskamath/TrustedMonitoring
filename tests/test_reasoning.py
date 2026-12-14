"""No credentials or live requests required."""
from types import SimpleNamespace

import pytest

from tm import data, metrics, monitor, run, scaling
from test_pipeline import FakeClient, _records


@pytest.mark.parametrize("model,effort,field", [
    (scaling.LUNA, "medium", "max_completion_tokens"),
    (scaling.SOL, "medium", "max_output_tokens"),
    (scaling.FLASH, "high", "max_tokens"),
])
def test_parameters(model, effort, field):
    cfg = monitor.load_config()["models"]
    params = monitor.request(cfg[model], "test")
    if model == scaling.SOL:
        assert params["reasoning"]["effort"] == effort
        assert not params["store"] and params["input"][0]["content"] == "test"
    else:
        assert params["reasoning_effort"] == effort
    if model == scaling.FLASH:
        # Support the repository default and the published pilot override.
        assert cfg[model]["max_tokens"] in (8192, 16384)
        for limit in (8192, 16384):
            assert monitor.request(dict(cfg[model], max_tokens=limit), "test")[field] == limit
    else:
        assert params[field] == 8192
    assert len(set(params) & {"max_tokens", "max_completion_tokens", "max_output_tokens"}) == 1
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


@pytest.mark.parametrize("model,endpoint,key", [
    (scaling.LUNA, "https://api.experientiallabs.ai/v1", "lab-test"),
    (scaling.FLASH, "https://api.experientiallabs.ai/v1", "lab-test"),
    (scaling.SOL, "https://api.openai.com/v1", "openai-test"),
])
def test_provider_keys(model, endpoint, key, tmp_path, monkeypatch):
    import sys
    cfg = monitor.load_config()
    assert run.protocol("abc", cfg, .02)["endpoints"][model] == endpoint
    monkeypatch.setattr(monitor, "ROOT", tmp_path)
    (tmp_path / ".env").write_text("LAB_API_KEY=lab-test\nOPENAI_API_KEY=openai-test\n")
    monkeypatch.setitem(sys.modules, "openai", SimpleNamespace(OpenAI=SimpleNamespace))
    client = monitor.make_client(cfg, model)
    assert (client.base_url, client.api_key) == (endpoint, key)


def test_sol_incomplete():
    usage = SimpleNamespace(input_tokens=130, output_tokens=8192,
                            output_tokens_details=SimpleNamespace(reasoning_tokens=8150))
    out = SimpleNamespace(status="incomplete", output_text="<score>5</score>", usage=usage)
    client = SimpleNamespace(responses=SimpleNamespace(create=lambda **kwargs: out))
    result = monitor._one_call(client, monitor.request(monitor.load_config()["models"][scaling.SOL], "q"))
    assert result["parse_status"] == "truncated"
    assert result["reasoning_tokens"] == 8150 and result["non_reasoning_tokens"] == 42


@pytest.mark.parametrize("first,passes", [(0, True), (None, False)])
def test_adaptive_reasoning_probe(tmp_path, first, passes):
    counts = iter([first, 0, 0, 44, 0])

    class Sol:
        def create(self, **kwargs):
            usage = SimpleNamespace(input_tokens=900, output_tokens=200,
                                    output_tokens_details=SimpleNamespace(reasoning_tokens=next(counts)))
            return SimpleNamespace(status="completed", output_text="<score>3</score>", usage=usage)

    items = data.select(data.records_to_items(*_records()), "train", 3, 2)
    path = tmp_path / "exp0" / scaling.SOL / "calls.jsonl"
    monitor.run(items, scaling.SOL, "baseline", 1, path, "exp0", workers=1,
                client=SimpleNamespace(responses=Sol()))
    row = metrics.summarize(metrics.load_log(path), scaling.SOL, 1, n_boot=2)
    assert bool(row["gate_pass"]) == passes
    if passes:
        assert row["zero_reasoning"] == 4 and row["invalid_usage"] == 0
        assert row["reasoning_tokens_per_item"] == pytest.approx(8.8)
        run.require_probe(tmp_path, scaling.SOL, monitor.load_config(), None)
    else:
        assert row["missing_reasoning"] == 1
