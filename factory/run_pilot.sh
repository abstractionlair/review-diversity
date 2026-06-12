#!/usr/bin/env bash
# Pilot driver — pinned roster, 2026-06-12. Run via:
#   ~/bin/vault exec openrouter -- bash factory/run_pilot.sh
# Generates 6 tasks per generator, implements each coherent task with all
# three implementers, harvests.
set -uo pipefail
cd "$(dirname "$0")/.."

GENERATORS=("anthropic/claude-sonnet-4.6" "openai/gpt-5.5")
IMPLEMENTERS=("openai/gpt-5.5" "anthropic/claude-haiku-4.5" "moonshotai/kimi-k2.5")
TASKS_DIR=factory/pilot/tasks
RUNS_DIR=factory/pilot/runs

if [ "${SKIP_GENERATE:-0}" != "1" ]; then
for gen in "${GENERATORS[@]}"; do
  echo "=== generate: $gen"
  python3 factory/generate.py --model "$gen" --n 6 --out "$TASKS_DIR" || echo "generate failed for $gen (continuing)"
done
fi

shopt -s nullglob
for task in "$TASKS_DIR"/*/; do
  [ -f "$task/meta.json" ] || continue
  for impl in "${IMPLEMENTERS[@]}"; do
    echo "=== implement: $(basename "$task") x $impl"
    python3 factory/implement.py --task "$task" --model "$impl" --out "$RUNS_DIR" --max-iters 8 \
      || echo "implement failed: $(basename "$task") x $impl (continuing)"
  done
done

echo "=== harvest"
python3 factory/harvest.py --runs "$RUNS_DIR" --out factory/pilot/harvest.jsonl
echo "=== pilot driver done"
