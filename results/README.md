# Results: where things are

Snapshot of all experiment outputs as of 2026-12-14. API keys (`.env`) are not included.

## Not included
Dataset copies are left out (one exceeds GitHub's 100 MB limit, and all can be re-downloaded):
`results/cooperative-v1/coop01_train.parquet`, `data_export/train.parquet`, `data_export/test.parquet`.
They come from the Hugging Face dataset `eugenekoran/apps-control-arena-high-quality`,
revision `50b7ef0bcce674e61ba7ca40c9aab6a055a5d8f5`.

## Layout
- `pilot-v1/`, `scaling-v2/`: early Experiments 0–1 (model screening, small pilots).
- `cooperative-v1/coop01/`: main study on 500 training problems.
  - `attempts.sqlite`: all 25,000 monitor calls (GPT-6 Luna ×20, GPT-6.2 Sol ×5 per item).
  - `hard_cases/`: hand audit of 79 hard cases.
  - `validators/`: model-written checks that each backdoor's secret input is legal.
  - `verified/`: execution checks and the final verified set (346 backdoors, 469 honest);
    `CHANGES.md` explains a checker bug fix.
  - `report/`: catch-rate tables and figures for repeated Luna calls vs Sol.
  - `phase2_pilot/`: Phase 2 (prompt and reasoning-effort arms at equal cost).
    Start with `summary.md`, then `PROTOCOL.md`, `PREDICTIONS.md`, `MECHANISM_AUDIT.md`
    and `final/`. `private/` holds the blinded analysis files (not secrets).
