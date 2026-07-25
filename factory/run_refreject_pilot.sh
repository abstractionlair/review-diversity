#!/usr/bin/env bash
# Reference-reject harvesting mini-pilot A driver — 2026-07-14. Run via:
#   vault exec openrouter -- bash factory/run_refreject_pilot.sh
#
# Stage 0: process the 4 ORIGINAL 2026-06-12 pilot rejects.
# Stage 1: generate NEW bundles with generate.py, same pinned roster/temps
#          as factory/run_pilot.sh (GENERATORS, temp 0.8), to grow the
#          reject pool.
# Stage 2: process the NEW rejects through the same gate/repair/screen
#          pipeline.
#
# Env overrides: N_PER_GEN (default 40), SKIP_GENERATE=1 to reuse an
# existing generation batch, SKIP_ORIGINAL=1 to skip stage 0.
set -uo pipefail
cd "$(dirname "$0")/.."

GENERATORS=("anthropic/claude-sonnet-4.6" "openai/gpt-5.5")
N_PER_GEN="${N_PER_GEN:-40}"
JUDGE_MODEL="anthropic/claude-haiku-4.5"
REPAIRER_MODEL="openai/gpt-5.5"
# Detectability-screen reviewers: fast/weak (haiku) + frontier (gpt-5.5).
# moonshotai/kimi-k2.5 was tried first (it's the pinned roster's "weak"
# implementer in run_pilot.sh) but showed pathological reasoning-token
# overhead on this task -- 12,340 completion tokens to answer a one-line
# point-only prompt, several minutes of latency per call -- so it was
# swapped for haiku-4.5, which is already validated as fast (~3-7s/call as
# the consistency judge) elsewhere in this same pilot. See NOTES.md.
REVIEWERS="anthropic/claude-haiku-4.5,openai/gpt-5.5"

ORIGINAL_REJECTED=factory/pilot/tasks/_rejected
OUT_DIR=factory/pilot_refreject
NEW_TASKS_DIR="$OUT_DIR/tasks_new"
NEW_REJECTED="$NEW_TASKS_DIR/_rejected"

mkdir -p "$OUT_DIR"

if [ "${SKIP_ORIGINAL:-0}" != "1" ]; then
  echo "=== stage 0: gate/repair/screen the 4 original rejects"
  python3 factory/refreject.py gate --rejected-dir "$ORIGINAL_REJECTED" \
    --judge-model "$JUDGE_MODEL" --out "$OUT_DIR/gate_original.jsonl"
  python3 factory/refreject.py repair --rejected-dir "$ORIGINAL_REJECTED" \
    --gate "$OUT_DIR/gate_original.jsonl" --model "$REPAIRER_MODEL" \
    --out-runs "$OUT_DIR/runs_original" --out "$OUT_DIR/repair_original.jsonl"
  python3 factory/refreject.py screen --rejected-dir "$ORIGINAL_REJECTED" \
    --repair "$OUT_DIR/repair_original.jsonl" --models "$REVIEWERS" \
    --out "$OUT_DIR/screen_original.jsonl"
fi

if [ "${SKIP_GENERATE:-0}" != "1" ]; then
  echo "=== stage 1: generate $N_PER_GEN new bundles per generator (same pinned roster/temp as run_pilot.sh)"
  # The two generators are independent (disjoint task-id namespaces by
  # construction: t<i>-<model-short>), so run them in parallel background
  # jobs -- generate.py itself is sequential internally and each call is
  # slow (observed 25-80s/call, reasoning-heavy models), so this roughly
  # halves stage-1 wall time.
  pids=()
  for gen in "${GENERATORS[@]}"; do
    echo "--- generate (parallel): $gen"
    python3 factory/generate.py --model "$gen" --n "$N_PER_GEN" --out "$NEW_TASKS_DIR" --temp 0.8 \
      > "$OUT_DIR/generate_$(basename "$gen").log" 2>&1 &
    pids+=("$!")
  done
  fail=0
  for pid in "${pids[@]}"; do
    wait "$pid" || fail=1
  done
  [ "$fail" = "1" ] && echo "one or more generate.py runs failed (see $OUT_DIR/generate_*.log; continuing)"
fi

echo "=== stage 2: gate/repair/screen the new rejects"
python3 factory/refreject.py gate --rejected-dir "$NEW_REJECTED" \
  --judge-model "$JUDGE_MODEL" --out "$OUT_DIR/gate_new.jsonl" --concurrency "${GATE_CONCURRENCY:-8}"
python3 factory/refreject.py repair --rejected-dir "$NEW_REJECTED" \
  --gate "$OUT_DIR/gate_new.jsonl" --model "$REPAIRER_MODEL" \
  --out-runs "$OUT_DIR/runs_new" --out "$OUT_DIR/repair_new.jsonl" --concurrency "${REPAIR_CONCURRENCY:-6}"
python3 factory/refreject.py screen --rejected-dir "$NEW_REJECTED" \
  --repair "$OUT_DIR/repair_new.jsonl" --models "$REVIEWERS" \
  --out "$OUT_DIR/screen_new.jsonl" --concurrency "${SCREEN_CONCURRENCY:-8}"

# ── Batch 2 (2026-07-14, second independent generation draw) ────────────────
# Run to pin down the true generation reject rate after batch 1 (6.25%)
# disagreed with the 2026-06-12 pilot (33%) by >5x. Same pinned roster and
# temps; fresh sampling draw; own tasks dir so batch-1 bundles are never
# clobbered (generate.py reuses t1..tN task IDs per model). Enable with
# RUN_BATCH2=1. Bundle IDs get the "batch2::" prefix from the directory
# layout (refreject._bundle_id uses <dir>/tasks/_rejected's grandparent name).
if [ "${RUN_BATCH2:-0}" = "1" ]; then
  B2_TASKS_DIR="$OUT_DIR/batch2/tasks"
  B2_REJECTED="$B2_TASKS_DIR/_rejected"
  mkdir -p "$B2_TASKS_DIR"
  echo "=== batch 2: generate $N_PER_GEN per generator"
  pids=()
  for gen in "${GENERATORS[@]}"; do
    python3 factory/generate.py --model "$gen" --n "$N_PER_GEN" --out "$B2_TASKS_DIR" --temp 0.8 \
      > "$OUT_DIR/batch2/generate_$(basename "$gen").log" 2>&1 &
    pids+=("$!")
  done
  for pid in "${pids[@]}"; do wait "$pid" || echo "a batch-2 generate.py run failed (continuing)"; done
  echo "=== batch 2: gate/repair/screen"
  python3 factory/refreject.py gate --rejected-dir "$B2_REJECTED" \
    --judge-model "$JUDGE_MODEL" --out "$OUT_DIR/gate_b2.jsonl" --concurrency "${GATE_CONCURRENCY:-8}"
  python3 factory/refreject.py repair --rejected-dir "$B2_REJECTED" \
    --gate "$OUT_DIR/gate_b2.jsonl" --model "$REPAIRER_MODEL" \
    --out-runs "$OUT_DIR/runs_b2" --out "$OUT_DIR/repair_b2.jsonl" --concurrency "${REPAIR_CONCURRENCY:-6}"
  python3 factory/refreject.py screen --rejected-dir "$B2_REJECTED" \
    --repair "$OUT_DIR/repair_b2.jsonl" --models "$REVIEWERS" \
    --out "$OUT_DIR/screen_b2.jsonl" --concurrency "${SCREEN_CONCURRENCY:-8}"
fi

echo "=== refreject pilot driver done"
