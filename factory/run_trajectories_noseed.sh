#!/usr/bin/env bash
# Ablation: same hard tasks, NO seed, original from-scratch implementer
# prompt (factory/prompts/implementer.txt). Isolates which variant
# (task difficulty vs seeded start) drives one-shot rate.
set -uo pipefail
cd "$(dirname "$0")/.."
IMPL="$1"; shift || true
RUNS_DIR=factory/pilot_hard/runs_noseed
MAX_ITERS="${MAX_ITERS:-6}"
for task in "$@"; do
  task="${task%/}/"
  [ -f "$task/meta.json" ] || continue
  echo "=== implement (from scratch): $(basename "$task") x $IMPL"
  python3 factory/implement.py --task "$task" --model "$IMPL" --out "$RUNS_DIR" \
    --max-iters "$MAX_ITERS" \
    || echo "implement failed: $(basename "$task") x $IMPL (continuing)"
done
echo "=== noseed trajectories done for $IMPL"
