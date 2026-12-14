#!/usr/bin/env bash
# Run in a detached WSL tmux session. No credentials on the command line.
set -euo pipefail
umask 077
cd -- "$(dirname -- "$0")"
ROOT="$(cd ../../../.. && pwd)"
source "$ROOT/.venv/bin/activate"
export PYTHONPATH="$ROOT/src" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
DIGEST=62c2f123652239984641bfd9b3cf728a292771bbd91027751b910afa61498905
exec >>private/process.log 2>&1
date -u
python3 -Bu collect.py --live --digest "$DIGEST"
python3 -Bu analyze.py --digest "$DIGEST"
date -u
