#!/usr/bin/env bash
# Mini-pilot B driver — hard-task + partial-seed variant, 2026-07-14.
# Same pinned roster/temps as factory/run_pilot.sh; recipe differs:
#   - generate_hard.py (4-file bundles: task.md, tests, reference.py, seed.py;
#     tasks require >=3 interacting behaviors, seed.py is a genuine partial
#     implementation, not a blank stub).
#   - implement.py --seed <task>/seed.py --prompt implementer_hard.txt (the
#     implementer extends/fixes the seed instead of starting from an empty
#     file). The harvest mechanism (harvest.py) is UNCHANGED.
#
# Run via:
#   ~/bin/vault exec openrouter -- bash factory/run_pilot_hard.sh
set -uo pipefail
cd "$(dirname "$0")/.."

GENERATORS=("anthropic/claude-sonnet-4.6" "openai/gpt-5.5")
IMPLEMENTERS=("openai/gpt-5.5" "anthropic/claude-haiku-4.5" "moonshotai/kimi-k2.5")
TASKS_DIR=factory/pilot_hard/tasks
RUNS_DIR=factory/pilot_hard/runs
MAX_ITERS="${MAX_ITERS:-6}"
GEN_N="${GEN_N:-6}"

if [ "${SKIP_GENERATE:-0}" != "1" ]; then
for gen in "${GENERATORS[@]}"; do
  echo "=== generate_hard: $gen"
  python3 factory/generate_hard.py --model "$gen" --n "$GEN_N" --out "$TASKS_DIR" || echo "generate_hard failed for $gen (continuing)"
done
fi

shopt -s nullglob
for task in "$TASKS_DIR"/*/; do
  [ -f "$task/meta.json" ] || continue
  for impl in "${IMPLEMENTERS[@]}"; do
    echo "=== implement (seeded): $(basename "$task") x $impl"
    python3 factory/implement.py --task "$task" --model "$impl" --out "$RUNS_DIR" \
      --max-iters "$MAX_ITERS" \
      --seed "${task}seed.py" \
      --prompt factory/prompts/implementer_hard.txt \
      || echo "implement failed: $(basename "$task") x $impl (continuing)"
  done
done

echo "=== harvest (unmodified harvest.py)"
python3 factory/harvest.py --runs "$RUNS_DIR" --out factory/pilot_hard/harvest.jsonl
echo "=== hard-task pilot driver done"
