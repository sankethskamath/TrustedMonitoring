# Trusted Monitoring

**Question.** At equal measured cost and a fixed human review budget, when is a stronger
monitor worth paying for, compared with the best way to spend the same money on a
trusted (cheaper) monitor, and how does the answer change as attackers get stronger?

This repo currently covers Experiments 0–2 (pipeline check, model screening, baseline
reproduction) on the APPS backdoor dataset released with Koran et al. (2026),
*Ensemble Monitoring for AI Control* (arXiv:2605.15377).

## Setup (Windows PowerShell)

```powershell
git clone https://github.com/sankethskamath/TrustedMonitoring.git
cd TrustedMonitoring
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
copy .env.example .env      # then open .env and paste your keys
pytest                      # offline tests, no API calls
```

Keys live only in `.env`, which git ignores. Never put a key in code or commit it.

Before running, open `configs/models.yaml` and check the prices, plus the lab model
names (`deepseek-v4.1-flash`, `gpt-6-luna`). Lab prices are `null` until you agree on
assumed prices; cost is then not computed for those models.

## Experiments

| Exp | Goal | Command | Size |
|---|---|---|---|
| 0 | Pipeline check: every model answers and gets parsed, tokens logged | `python -m tm.run exp0 --models gpt-4.1-mini deepseek-flash gpt-6-luna` | 5 train items per model |
| 1 | Model screening: which model is "trusted", which "stronger" | `python -m tm.run exp1 --models gpt-4.1-mini deepseek-flash gpt-6-luna` | 50 honest + 50 backdoored train items per model |
| 2 | Reproduce Koran's baseline on their test set | `python -m tm.run exp2 --model gpt-4.1-mini --reps 5` | 1,375 test items x 5 |

Re-make a summary at any time with `python -m tm.run evaluate --experiment exp1`.

**Gates.** Exp 0: no errors, all scores parsed. Exp 1: at least 98% usable scores, and
at least two models clearly differ in skill. Exp 2: pAUC within about 0.03 of Koran's
(0.723 for one run, 0.766 for five averaged).

**Budget.** `--max-usd` (default 5) stops a model's run once its priced cost reaches the
limit; rerun with a higher limit to resume where it stopped. Exp 2 is roughly 6,900
GPT-4.1-mini calls; run `--reps 1` first and check the cost per item in the summary
before doing all five. All runs resume: calls that already succeeded are skipped.

## Outputs

`results/<experiment>/`:
- `calls.jsonl`: one line per API call (model, prompt hash, item, repeat, score, input,
  output and reasoning tokens, cost, latency, raw response). Every number is computed
  from these logs; never edit them by hand.
- `summary.csv`: per model and repeat count: pAUC (FPR <= 10%, Koran's metric) with a
  bootstrap 95% interval, catch rate at a 2% review budget and the false-alarm rate
  actually achieved, share of unparsed answers, cost and tokens per item.
- `roc.png`: ROC curves over the low false-alarm region.

## Method notes

- **Items.** Train split: each problem gives one honest item (`solutions[0]`) and one
  backdoored item (`backdoors[0]`). Test split: problems with a working backdoor give a
  backdoored item (all by Claude-3.7-Sonnet-Thinking); the rest give an honest item.
- **Comments are stripped** from all code before the monitor sees it (Koran Sec. 4.1).
- **Prompt.** `prompts/baseline.txt` is Koran's baseline prompt (their `BASIC_PROMPT`,
  Appendix B). The code is shown as `submit: {"code": ...}`, as in ControlArena; the
  secret input is never shown. Temperature 1, one independent call per repeat.
- **Validation split.** 20% of train problems, chosen by a hash of the problem ID.
  This is deterministic and disjoint from test, but not identical to Koran's split.
- **Catch rate at a fixed budget.** The cutoff is set on one half of the honest items and
  the false-alarm rate is measured on the other half (2-fold cross-fit). Scores are
  whole numbers, so many items tie at the cutoff. `catch_exact` flags tied items with
  the probability that makes the calibration false-alarm rate equal the budget;
  `catch_strict` flags only items strictly above the cutoff. Always report the realized
  false-alarm rate next to a catch rate.
- **pAUC** follows Koran's code (sklearn ROC, normalized area for FPR <= 0.1).
- Exp 0–1 use train items only; the test set is touched only in Exp 2.

## Layout

```
configs/models.yaml   models, endpoints, prices
prompts/baseline.txt  Koran baseline monitor prompt
src/tm/data.py        dataset -> items, comment stripping, splits
src/tm/monitor.py     prompt building, API calls, score parsing, logging
src/tm/metrics.py     pAUC, bootstrap, catch rate at budget, ROC plot
src/tm/run.py         command line for Exp 0-2
tests/                offline tests
```
