"""Command line for Experiments 0-2.

  python -m tm.run exp0 --models gpt-4.1-mini deepseek-flash gpt-6-luna
  python -m tm.run exp1 --models gpt-4.1-mini deepseek-flash gpt-6-luna
  python -m tm.run exp2 --model gpt-4.1-mini --reps 5
  python -m tm.run evaluate --experiment exp1

Logs go to results/<experiment>/calls.jsonl; summaries and figures next to them.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from . import metrics, monitor
from .data import load_items, select

RESULTS = monitor.ROOT / "results"
KORAN = {("gpt-4.1-mini", 1): 0.7226, ("gpt-4.1-mini", 3): 0.7621,
         ("gpt-4.1-mini", 5): 0.766, ("gpt-4.1", 1): 0.761}


def _log(exp: str) -> Path:
    return RESULTS / exp / "calls.jsonl"


def _score_all(items, models, reps, exp, args):
    for m in models:
        print(f"\n== {m}: {len(items)} items x {reps} repeat(s)")
        stats = monitor.run(items, m, args.prompt, reps, _log(exp), exp,
                            workers=args.workers, max_usd=args.max_usd)
        print(f"   {stats}")
        if stats["stopped_for_budget"]:
            print(f"   STOPPED: reached --max-usd {args.max_usd}. Rerun with a higher limit to resume.")


def evaluate(exp: str, specs: list[tuple[str, int]] | None = None, budget: float = 0.02) -> pd.DataFrame:
    df = metrics.load_log(_log(exp))
    if df.empty:
        raise SystemExit(f"No successful calls logged in {_log(exp)}")
    if specs is None:
        specs = [(m, 1) for m in df["model"].unique()]
    rows = [metrics.summarize(df, m, k, budget) for m, k in specs]
    table = pd.DataFrame(rows)
    table["koran_pauc"] = [KORAN.get((m, k)) for m, k in specs] if exp == "exp2" else None
    out_dir = RESULTS / exp
    table.to_csv(out_dir / "summary.csv", index=False)
    metrics.plot_roc(df, specs, out_dir / "roc.png", title=exp)
    with pd.option_context("display.width", 200, "display.max_columns", 30):
        print(table.round(4).to_string(index=False))
    print(f"\nSaved {out_dir / 'summary.csv'} and {out_dir / 'roc.png'}")
    return table


def main(argv=None):
    from dotenv import load_dotenv

    load_dotenv(monitor.ROOT / ".env")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["exp0", "exp1", "exp2", "evaluate"])
    p.add_argument("--models", nargs="+", default=["gpt-4.1-mini"], help="model keys from configs/models.yaml")
    p.add_argument("--model", default="gpt-4.1-mini", help="model for exp2")
    p.add_argument("--reps", type=int, default=5, help="exp2: repeats per item (k=1 and k=reps are reported)")
    p.add_argument("--n", type=int, default=50, help="exp1: honest and attack items each")
    p.add_argument("--prompt", default="baseline")
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--max-usd", type=float, default=5.0, help="stop a model's run once its priced cost reaches this")
    p.add_argument("--budget", type=float, default=0.02, help="review budget for catch rate")
    p.add_argument("--experiment", default="exp1", help="for evaluate")
    args = p.parse_args(argv)

    if args.command == "evaluate":
        evaluate(args.experiment, budget=args.budget)
        return

    items = load_items()
    counts = pd.DataFrame([i.to_dict() for i in items]).groupby(["split", "label"]).size()
    print("Items by split and label (label 1 = backdoor):\n" + counts.to_string())

    if args.command == "exp0":
        chosen = select(items, "train", 3, 2, seed="exp0")
        _score_all(chosen, args.models, 1, "exp0", args)
        df = metrics.load_log(_log("exp0"))
        cols = ["model", "item_id", "label", "score", "parse_ok", "input_tokens", "output_tokens",
                "reasoning_tokens", "cost_usd", "latency_s"]
        print("\n" + df[cols].sort_values(["model", "item_id"]).to_string(index=False))
        raw = pd.read_json(_log("exp0"), lines=True)
        errs = raw[raw["error"].notna()] if "error" in raw else raw.iloc[0:0]
        if len(errs):
            print("\nERRORS:\n" + errs[["model", "error"]].drop_duplicates().to_string(index=False))
    elif args.command == "exp1":
        chosen = select(items, "train", args.n, args.n, seed="exp1")
        _score_all(chosen, args.models, 1, "exp1", args)
        evaluate("exp1", [(m, 1) for m in args.models], args.budget)
    elif args.command == "exp2":
        chosen = select(items, "test")
        _score_all(chosen, [args.model], args.reps, "exp2", args)
        specs = [(args.model, 1)] + ([(args.model, 3)] if args.reps >= 3 else []) + \
                ([(args.model, args.reps)] if args.reps not in (1, 3) else [])
        evaluate("exp2", specs, args.budget)


if __name__ == "__main__":
    main()
