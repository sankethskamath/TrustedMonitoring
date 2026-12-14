#!/usr/bin/env bash
# Run in a detached WSL tmux session. No credentials on the command line.
set -euo pipefail
umask 077
cd -- "$(dirname -- "$0")"
ROOT="$(cd ../../../.. && pwd)"
source "$ROOT/.venv/bin/activate"
export PYTHONPATH="$ROOT/src" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
DIGEST=d728950c3e24701ed2197c2c602df4ac370d82b41e17d48926ff74bb5d7dfe4c
exec >>private/process.log 2>&1
date -u
python3 -Bu collect.py --live --digest "$DIGEST"
python3 -Bu analyze.py --digest "$DIGEST"
date -u
