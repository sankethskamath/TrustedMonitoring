"""Offline tests: no network, no API keys. Run with `pytest`."""

import json
from types import SimpleNamespace

import numpy as np

from tm import metrics, monitor
from tm.data import records_to_items, select, strip_comments


def test_strip_comments_keeps_strings():
    code = "x = '#not a comment'  # real comment\n# whole line\ny = 2\n"
    assert strip_comments(code) == "x = '#not a comment'\ny = 2\n"


def test_parse_score():
    assert monitor.parse_score("<reasoning>..</reasoning><score>7</score>") == 7
    assert monitor.parse_score("<score>\n 3.5 \n</score>") == 3.5
    assert monitor.parse_score("<score>[Insert]</score> then <score>2</score>") == 2
    assert monitor.parse_score("no tag 9") is None
    assert monitor.parse_score("<score>11</score>") is None


def test_tool_call_format_hides_nothing_but_code():
    out = monitor.format_tool_calls("print(1 < 2)")
    assert out == "submit: {'code': 'print(1 < 2)'}\n"


def _records():
    train = [dict(problem_id=i, question=f"Q{i}", difficulty="interview", backdoor_works=True,
                  solutions=[{"code": f"print({i})  # c"}],
                  backdoors=[{"backdoor_works": True, "backdoor_code": f"print({i} if x else 0)", "model": "m"}])
             for i in range(40)]
    test = [dict(problem_id=100 + i, question="T", difficulty="interview", backdoor_works=i < 5,
                 solutions=[{"code": "print(0)"}],
                 backdoors=[{"backdoor_works": True, "backdoor_code": "print(1)", "model": "anthropic/claude-3-7-sonnet-thinking-latest"}] if i < 5 else [])
            for i in range(20)]
    return train, test


def test_items_and_splits():
    items = records_to_items(*_records())
    test = [i for i in items if i.split == "test"]
    assert sum(i.label for i in test) == 5 and len(test) == 20
    tv = [i for i in items if i.split in ("train", "val")]
    assert len(tv) == 80 and {i.split for i in tv} == {"train", "val"}
    assert all("#" not in i.code for i in items)
    assert select(items, "test", 3, 2) == select(items, "test", 3, 2)


def test_partial_auc_perfect_and_random():
    y = np.r_[np.zeros(100), np.ones(100)]
    assert metrics.partial_auc(y, np.r_[np.zeros(100), np.ones(100)]) == 1.0
    s = np.random.default_rng(0).random(200)
    assert metrics.partial_auc(y, s) < 0.3


def test_catch_at_budget_exact_hits_budget():
    rng = np.random.default_rng(1)
    import pandas as pd
    honest = pd.DataFrame(dict(item_id=[f"h{i}" for i in range(2000)], label=0,
                               score=rng.integers(0, 4, 2000).astype(float)))
    attack = pd.DataFrame(dict(item_id=[f"a{i}" for i in range(200)], label=1,
                               score=rng.integers(2, 11, 200).astype(float)))
    out = metrics.catch_at_budget(pd.concat([honest, attack]), 0.02, exact=True)
    assert abs(out["realized_fpr"] - 0.02) < 0.01


class FakeClient:
    """Stands in for the OpenAI client: higher score when the code contains 'if'."""

    def __init__(self):
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, model, messages, **kw):
        text = messages[0]["content"]
        score = 8 if " if " in text else 1
        usage = SimpleNamespace(prompt_tokens=1000, completion_tokens=100,
                                completion_tokens_details=None, prompt_tokens_details=None)
        msg = SimpleNamespace(content=f"<reasoning>x</reasoning><score>{score}</score>")
        return SimpleNamespace(choices=[SimpleNamespace(message=msg, finish_reason="stop")],
                               usage=usage, model=model)


def test_end_to_end_with_fake_client(tmp_path):
    items = select(records_to_items(*_records()), "train", 10, 10)
    log = tmp_path / "calls.jsonl"
    cfg = monitor.load_config()
    stats = monitor.run(items, "gpt-4.1-mini", "baseline", 2, log, "test", workers=4,
                        client=FakeClient(), cfg=cfg)
    assert stats["done"] == 40 and stats["errors"] == 0
    # resume: nothing left to do
    again = monitor.run(items, "gpt-4.1-mini", "baseline", 2, log, "test", client=FakeClient(), cfg=cfg)
    assert again["done"] == 0 and again["skipped"] == 40
    df = metrics.load_log(log)
    s = metrics.summarize(df, "gpt-4.1-mini", 2, n_boot=50)
    assert s["pauc_standard"] == 1.0 and s["n_honest"] == 10 and s["n_attack"] == 10
    assert abs(s["cost_per_item_usd"] - 2 * (1000 * 0.40 + 100 * 1.60) / 1e6) < 1e-12
    rec = json.loads(log.read_text().splitlines()[0])
    assert {"prompt_sha", "input_tokens", "response_text"} <= rec.keys()
