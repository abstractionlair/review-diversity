#!/usr/bin/env bash
# Mini-pilot C trajectories — from-scratch, FULL pytest output feedback
# (factory/prompts/implementer.txt, unmodified — same shape as pilot B's
# run_trajectories_noseed.sh). No seed used: the design point of this
# pilot is that difficulty comes from the ALGORITHM under a complete spec,
# not from constrained context, so the cleanest test gives the implementer
# everything (full test file, full pytest output) and asks whether
# algorithmic depth alone produces multi-commit debugging.
#
# Usage: bash factory/run_trajectories_algdepth.sh <impl-model> <task-dir>...
set -uo pipefail
cd "$(dirname "$0")/.."
IMPL="$1"; shift || true
RUNS_DIR=factory/pilot_algdepth/runs
MAX_ITERS="${MAX_ITERS:-6}"
for task in "$@"; do
  task="${task%/}/"
  [ -f "$task/meta.json" ] || continue
  echo "=== implement (from scratch, full output): $(basename "$task") x $IMPL"
  python3 factory/implement.py --task "$task" --model "$IMPL" --out "$RUNS_DIR" \
    --max-iters "$MAX_ITERS" \
    || echo "implement failed: $(basename "$task") x $IMPL (continuing)"
done
echo "=== algdepth trajectories done for $IMPL"
