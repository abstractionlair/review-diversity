# Bug Factory Micro-Pilot — Results and Go/No-Go

**Run:** 2026-06-12. Roster pinned in `factory/run_pilot.sh`.
Generators: `anthropic/claude-sonnet-4.6`, `openai/gpt-5.5`.
Implementers: `openai/gpt-5.5` (frontier), `anthropic/claude-haiku-4.5`
(mid), `moonshotai/kimi-k2.5` (weak). Temp 0.8 (gen) / 0.7 (impl),
`--n 6` per generator, `--max-iters 8`.

## Headline: the trajectory-harvest premise failed. Decisive NO-GO as specced.

The factory assumes implementers take several commits to reach green,
leaving buggy intermediate states to harvest. They don't.

| Implementer tier | runs | one-shot success | multi-commit (≥2, success) | non-success |
|---|---|---|---|---|
| frontier (gpt-5.5) | 8 | 8 | 0 | 0 |
| mid (haiku-4.5) | 8 | 7 | 1 | 0 |
| weak (kimi-k2.5) | 8 | 8 | 0 | 0 |
| **total** | **24** | **23** | **1** | **0** |

**Harvest: 1 primary bug, 0 probes, from 24 trajectories (~4%).** Against
the spec's decision band (multi-commit yield ≥ 30% on at least one tier),
this fails by a wide margin: best tier 12.5%, two tiers at 0%.

### Why, and why the obvious fix won't work

The generated tasks are too easy for every implementer in reach. The
load-bearing detail: **even kimi-k2.5 (the weak tier) one-shots them.**
So "use weaker implementers" is not an available lever — the binding
constraint is task difficulty, and one-shot generation at temp 0.8 does
not produce tasks hard enough to force a debugging loop in any roster
model. This is exactly the failure mode the pilot existed to detect,
caught for a few dollars before any scaling.

## The unexpected ore: generation rejects

Coherence: **8 of 12 bundles passed the gates (67%); 4 rejected**, all on
gate 2 (reference solution fails its own test suite). Two of the four are
clean single-bug candidates:

- `t3-gpt-5.5` — version-string parser, reference fails 1 of 12 tests
  (missing `ValueError` on invalid input).
- `t4-gpt-5.5` — CSV parser, reference fails 7 of 13 (quoting/delimiter
  edge cases — borderline, multi-defect).
- `t1`, `t2` (sonnet) — references fail 2/12 and 24/31; the latter is a
  wreck, not a bug.

These buggy *references* are real model mistakes with the same
zero-contamination property as trajectory bugs, and they come with a
known failing test pointing at the defect. **Generation-reject yield
(~17% of bundles, and the few-failing-test subset is cleaner) exceeds
trajectory yield (~4%).** The factory's actual product is buggy first-
draft references, not debugging trajectories.

## Other metrics (thin, given near-zero harvest)

- Cost: low single-digit dollars for 12 generations + 24 trajectories.
- One-shot rate is itself a finding for the experiment proper: on these
  tasks, model tier did not separate on solve-in-one-shot (23/24 across
  frontier/mid/weak alike) — consistent with the tasks sitting below all
  three tiers' ceiling.
- Screening, diversity, smoke-recall, contract-completeness, bias-probe:
  not computed — only 1 harvested bug, insufficient to populate them.

## Recommendation

NO-GO on the factory **as specified** (debugging-trajectory harvest).
Two live options, decision deferred to Scott (2026-06-12, open):

1. **Pivot to reference-reject harvesting.** Seed `implement.py` from the
   buggy reference; the repair diff to green is the answer key. Promotes
   the gate-2 rejects from discarded waste to the primary bug source.
   Requires: an `implement.py --seed-reference` mode, harvest support for
   repair runs, an eligibility rule (low failing-test count, e.g. ≤2),
   an `origin: reference-reject` vs `origin: trajectory` tag, and a quick
   referee pass since it changes the corpus population. Optionally add a
   harder-task generation knob to test whether trajectories ever yield.
2. **Shelve the factory arm.** Lean the corpus on the 330 mined
   candidates alone (mined-arm target grows toward ~100 per the power
   sim), and report this pilot as a clean negative result in the writeup.

Either way this is a genuine, publishable finding: a debugging-trajectory
bug factory collapses because current models one-shot easy tasks, and the
bugs were hiding in the generation failures that were being discarded.

## Provenance

Trajectories: `factory/pilot/runs/` (24 dirs, git history + `meta.jsonl`
per run). Rejects: `factory/pilot/tasks/_rejected/` (4, with `gate.json`).
Harvest: `factory/pilot/harvest.jsonl` (1 record). Driver:
`factory/run_pilot.sh`.
