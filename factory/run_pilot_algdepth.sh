#!/usr/bin/env bash
# Mini-pilot C driver — algorithmic-depth generation, 2026-07-14.
# One generation call per assigned DOMAIN (see factory/generate_algdepth.py
# _DOMAINS) — domain rotation is deterministic, not left to model choice
# (pilot B's clustering lesson). Generates the 4-file bundle (task.md,
# tests, reference.py, seed.py) and runs it through gates 1-4 (reused from
# factory.generate / factory.generate_hard).
#
# Run via:
#   ~/bin/vault exec openrouter -- bash factory/run_pilot_algdepth.sh
#
# Env overrides:
#   GEN_MODEL   generator model (default openai/gpt-5.5 — pilot B found
#               this tier had much higher coherence than sonnet-4.6 on a
#               demanding, constant-tuning-heavy prompt: 6/6 vs 2/6)
#   DOMAINS     comma-separated subset of domain slugs (default: all 9)
set -uo pipefail
cd "$(dirname "$0")/.."

GEN_MODEL="${GEN_MODEL:-openai/gpt-5.5}"
DOMAINS="${DOMAINS:-}"
TASKS_DIR=factory/pilot_algdepth/tasks

echo "=== generate_algdepth: $GEN_MODEL (domains=${DOMAINS:-all})"
python3 factory/generate_algdepth.py --model "$GEN_MODEL" --out "$TASKS_DIR" \
  ${DOMAINS:+--domains "$DOMAINS"} \
  || echo "generate_algdepth failed (continuing; partial output is data)"

echo "=== algdepth generation driver done"
