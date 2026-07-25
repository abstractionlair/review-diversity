#!/usr/bin/env bash
# Constrained-context (blind) trajectory runner — mini-pilot B follow-up.
# The implementer never sees the test file; per-iteration feedback is
# failing test NAMES only (--feedback names). Two arms:
#   ARM=seeded  -> starts from seed.py, implementer_blind_seed.txt
#   ARM=scratch -> empty start, implementer_blind.txt
# Usage:
#   ARM=seeded  bash factory/run_trajectories_blind.sh <implementer-id> <task-dir>...
set -uo pipefail
cd "$(dirname "$0")/.."
IMPL="$1"; shift || true
ARM="${ARM:-scratch}"
MAX_ITERS="${MAX_ITERS:-6}"
if [ "$ARM" = "seeded" ]; then
  RUNS_DIR=factory/pilot_hard/runs_blind_seeded
  PROMPT=factory/prompts/implementer_blind_seed.txt
else
  RUNS_DIR=factory/pilot_hard/runs_blind_scratch
  PROMPT=factory/prompts/implementer_blind.txt
fi
for task in "$@"; do
  task="${task%/}/"
  [ -f "$task/meta.json" ] || continue
  echo "=== implement (blind/$ARM): $(basename "$task") x $IMPL"
  if [ "$ARM" = "seeded" ]; then
    python3 factory/implement.py --task "$task" --model "$IMPL" --out "$RUNS_DIR" \
      --max-iters "$MAX_ITERS" --feedback names \
      --seed "${task}seed.py" --prompt "$PROMPT" \
      || echo "implement failed: $(basename "$task") x $IMPL (continuing)"
  else
    python3 factory/implement.py --task "$task" --model "$IMPL" --out "$RUNS_DIR" \
      --max-iters "$MAX_ITERS" --feedback names \
      --prompt "$PROMPT" \
      || echo "implement failed: $(basename "$task") x $IMPL (continuing)"
  fi
done
echo "=== blind/$ARM trajectories done for $IMPL"
