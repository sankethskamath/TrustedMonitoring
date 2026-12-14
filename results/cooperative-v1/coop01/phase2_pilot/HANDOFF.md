# Phase 2 complete · 2026-12-14 ET

All 13,040 observations are saved. Collection is closed. Use the [final report](summary.md) and the [offline replication commands](ANALYSIS_METHODS.md). All launch instructions below are historical.

## Archived continuation · 2026-12-14 ET

The user authorized immediate personal completion. The [Responses checks](DIRECT.md) passed. The latest digest is `4fa0154fa59660b2739293c084e540695f2447cefa27a3d57a905957581c42a8` from recovery_manifest.json. Use only the current continue.sh launcher. It automatically runs the frozen offline analysis after completion. Retain all previous manifests and the single private ledger. A and C now use personal Responses max and B personal Chat medium. All 6,522 earlier successes, the two earlier personal max refusals, the third diagnostic refusal, other failed attempts and their outstanding reservations stay in the ledger. The [one-time recovery](RECOVERY.md) addresses a later unclassified HTTP 400 after 12,605 observations. No other permanent errors are excused. The fixed doses are 5 / 8 / 3. Never change the design, reset the ledger or run a second collector.

From the repository root, inspect progress with the following commands.

```bash
cd results/cooperative-v1/coop01/phase2_pilot
python3 -B status.py
tail -8 private/process.log
tmux has-session -t coop01_phase2
```

Only for a safe restart with no active collector, use `tmux new-session -d -s coop01_phase2 -c "$PWD" bash ./continue.sh` in this folder. Respect all pause conditions. For evidence coding use [MECHANISM.md](MECHANISM.md). No efficacy checks until completion.

## Historical checkpoint

### Phase 2 checkpoint · 2026-12-13 ET

Full-cohort execution authorized by the user. No new baseline or Sol calls, no D, no execution of submissions, no held-out access, no push. Personal spending hard cap $15 including preflight and retries, 50M tokens combined, no paid lab overage. Keep private/ local. Never clear the ledger or re-freeze after inference.

* 4238d4a froze the revised B/C prompt, 815-item design, scheduler, analysis and audit. The first read-only lab account check revealed a daily Pro credit allowance instead of a token window. Its archived SQLite file contains zero attempts.
* 3a50408 froze the credit-aware amendment and five paired synthetic lab checks before model requests. All 20 offline tests passed. Independently verified 346 attacks, 469 honest, 23 persistent. Stage 1 predictions preserved.
* Run digest is `705e2e6a104d71518c60ac40574b781546ad575d27c433b7ca3b408e962f1057`. Started the approved run under tmux session coop01_phase2. The launcher automatically advances only after successful preflight and cost checks. Progress can change after this checkpoint.

From repository root, use WSL Bash.

```bash
source .venv/bin/activate
export PYTHONPATH="$PWD/src" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
cd results/cooperative-v1/coop01/phase2_pilot
DIGEST=705e2e6a104d71518c60ac40574b781546ad575d27c433b7ca3b408e962f1057
tmux has-session -t coop01_phase2
python3 -B status.py
tail -8 private/process.log
```

If the process is active, monitor it, never launch a second copy. On pause inspect the reason. Do not bypass an inconclusive effort check, unsupported setting, billing or budget stop. If interrupted and safe to resume, use the tmux launch in PROTOCOL.md with the same digest. Only when complete run `python3 -B analyze.py --digest "$DIGEST"`, then perform MECHANISM.md coding with no new inference and prepare the final report and reviewed local commit. Follow AMENDMENTS.md. No efficacy review until freeze and completion.
