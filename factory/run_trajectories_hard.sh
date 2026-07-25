#!/usr/bin/env bash
# Mini-pilot B trajectory runner — one implementer per invocation, so the
# three tiers can run in parallel (run dirs are unique per task x model x
# timestamp; harvest runs once at the end, separately).
#
# Usage:
#   OPENROUTER_API_KEY=... bash factory/run_trajectories_hard.sh <implementer-model-id> [task ...]
# If no task dirs are given, all coherent tasks under factory/pilot_hard/tasks are run.
set -uo pipefail
cd "$(dirname "$0")/.."

IMPL="$1"; shift || true
TASKS_DIR=factory/pilot_hard/tasks
RUNS_DIR=factory/pilot_hard/runs
MAX_ITERS="${MAX_ITERS:-6}"

if [ "$#" -gt 0 ]; then
  TASKS=("$@")
else
  shopt -s nullglob
  TASKS=("$TASKS_DIR"/*/)
fi

for task in "${TASKS[@]}"; do
  task="${task%/}/"
  [ -f "$task/meta.json" ] || continue
  echo "=== implement (seeded): $(basename "$task") x $IMPL"
  python3 factory/implement.py --task "$task" --model "$IMPL" --out "$RUNS_DIR" \
    --max-iters "$MAX_ITERS" \
    --seed "${task}seed.py" \
    --prompt factory/prompts/implementer_hard.txt \
    || echo "implement failed: $(basename "$task") x $IMPL (continuing)"
done
echo "=== trajectories done for $IMPL"
