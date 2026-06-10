# Specification: Bug Factory Micro-Pilot

**Feature ID:** feature_002
**Version:** 1.0
**Status:** Draft
**Created:** 2026-06-10
**Author:** spec-writer (Claude), with Scott
**Source:** docs/PLAN.md (corpus phase, planted-bug fallback question); 2026-06-10 design discussion

## Overview

The bug factory generates corpus bugs by construction instead of mining:
a **generator** model produces a coding task (natural-language statement +
test suite + reference solution); an **implementer** model works the task
in a scripted code–test–debug loop with a git commit per iteration. When a
trajectory takes multiple commits to reach green, the last failing state
is a buggy program and the final diff is its fix — a (bug, answer-key)
pair with exact ground truth, zero contamination (the code never existed
publicly), and bugs that are *real model mistakes*, not planted ones.

This spec covers a **micro-pilot only** (~12 trajectories): enough to
measure yield, bug quality, and cost before deciding whether a factory
arm (N≈150–300, the scale the power simulation says H1 and the H2
interaction need) joins the mined-bug arm in the corpus. Uncertain
usefulness is the premise; the pilot is designed to resolve it cheaply.

Key design split (from discussion): the test suite is the **oracle** —
ground truth is suite state, definitionally — but not the **reviewer's
contract**. Reviewers (in the eventual experiment) see the task statement
and code only. A harvested bug that is only a bug per a hidden test detail
is unknowable to a reviewer, so harvested bugs pass a human
**NL-visibility screen**: detectable from task statement + code alone.

## Feature Scope

### Included

- `factory/generate.py` — produce and coherence-gate task bundles.
- `factory/implement.py` — run the scripted implement-test-commit loop.
- `factory/harvest.py` — extract (buggy state, fix diff, failing tests)
  from qualifying trajectories.
- `factory/screen.py` — record human screening verdicts per harvested bug.
- `factory/pilot/` — committed pilot outputs: trajectory metadata,
  harvest records, screen verdicts, cost accounting, and a summary of the
  pilot metrics (below).

### Excluded (Not in This Feature)

- Production-scale generation, the full generator × implementer
  round-robin grid, and integration with `corpus/` formats. (The pilot
  informs whether to spec that at all.)
- Bisecting multi-bug intermediate states; pilot harvests only the last
  failing state per trajectory.
- Any reviewing/scoring of the harvested bugs (Phase 2 harness).
- Mined-arm corpus work (`specs/proposed/corpus.md` — separate feature).

### Deferred

- Recovering additional bugs per trajectory via per-commit test-result
  bisection (clean states where exactly one failing-test cluster remains).

## User/System Perspective

Scott runs three commands (generate, implement, harvest), then screens
the harvested bugs (~minutes each). The pilot directory then answers, with
committed numbers: coherence rate of generated bundles, one-shot rate per
implementer, multi-commit yield, NL-visibility pass rate, an
interestingness distribution, and cost per usable bug — i.e., a go/no-go
basis for the factory arm.

## Value Delivered

Resolves the factory's uncertain usefulness for the price of ~12 short
model trajectories. Also a standalone publishable artifact: the factory
method plus pilot results stands on its own as a blog post regardless of
the go/no-go outcome.

## Interface Contract

Python ≥ 3.11. Model calls go through OpenRouter (one env var,
`OPENROUTER_API_KEY`); `requests` or stdlib `urllib` only; `pytest` and
`git` on PATH. All prompts are committed files under `factory/prompts/`;
all calls are non-agentic single completions with pinned model IDs and
temperature recorded per call. Every script exits 0 on success, non-zero
on failure.

### Function: generate.py (CLI)

```
python factory/generate.py --model <openrouter-model-id> --n 6 \
                           --out factory/pilot/tasks [--temp 0.8]
```

**Purpose:** Produce task bundles and apply the coherence gate.

**Behavior:** For each of `--n` attempts, one generation call requests a
bundle: `task.md` (NL statement), `tests/test_task.py`, `reference.py`.
Each bundle is gated, in a sandboxed temp dir with a per-suite timeout
(default 60 s):

1. Suite runs and **fails** against a trivial stub (every function/class
   in `reference.py`'s public surface replaced by `raise
   NotImplementedError`) — rejects vacuous suites.
2. Suite runs and **passes** against `reference.py` — rejects
   unsatisfiable or broken suites.
3. Suite passes against `reference.py` **twice** — rejects
   nondeterministic suites.

Gated bundles land in `--out/<task-id>/` (task-id = `t<seq>-<model
short-name>`); rejected bundles land in `--out/_rejected/<task-id>/` with
the failure reason in `gate.json`. Raw generation transcripts are saved
alongside either way.

**Returns:** Summary line: `N requested, K coherent, reasons for
rejects`. The coherence rate is a pilot metric — rejects are data, not
errors.

**Raises (non-zero exit):** API errors after 3 retries with backoff →
exit 1 naming the model and attempt. Missing `OPENROUTER_API_KEY` →
exit 2.

**Postconditions:** every bundle under `--out` (non-rejected) passed all
three gates; `bundle.json` records model ID, temperature, token counts,
gate results, timestamps.

### Function: implement.py (CLI)

```
python factory/implement.py --task factory/pilot/tasks/t3-gen/ \
                            --model <openrouter-model-id> \
                            --out factory/pilot/runs [--max-iters 8] [--temp 0.7]
```

**Purpose:** The scripted code–test–debug loop.

**Behavior:** Creates `--out/<run-id>/` (run-id =
`<task-id>__<impl-model-short>`) containing a fresh git repo with
`task.md` and `tests/` committed as the initial commit. Tests are
**read-only to the model**: the implementer prompt contains task.md, the
test files, the current `solution.py` (empty on iteration 1), and the
previous iteration's pytest output; the model returns the complete new
`solution.py` and nothing else. Each iteration: write file → run suite
(sandboxed, timeout) → `git commit` (message records iteration number and
pass/fail counts) → stop on all-pass or `--max-iters`.

**Returns:** `meta.jsonl` in the run dir, one line per iteration: commit
SHA, tests passed/failed (names), wall time, token counts, model ID,
temperature. Final line records outcome: `success` | `exhausted` |
`aborted`.

**Raises (non-zero exit):** Unparseable model output (no extractable
Python file) → one retry with an explicit format reminder appended; a
second failure aborts the trajectory with outcome `aborted` (recorded —
aborts are data). API errors as in generate.py.

**Preconditions:** task dir passed the coherence gate (`bundle.json`
present with `"gated": true`).

**Postconditions:** the run dir's git history has exactly one commit per
iteration plus the initial commit; test files byte-identical to the
bundle's in every commit (enforced: the loop re-copies tests from the
bundle before each test run and fails loudly if the model's output tried
to include test content).

### Function: harvest.py (CLI)

```
python factory/harvest.py --runs factory/pilot/runs \
                          --out factory/pilot/harvest.jsonl
```

**Purpose:** Extract (bug, fix) pairs from qualifying trajectories.

**Behavior:** A run qualifies iff outcome is `success` and it has ≥ 2
solution commits (the implementer did not one-shot it). For each
qualifying run, emit one Harvest record for the **last failing commit**:
the buggy `solution.py`, the fix diff (last failing → first passing
commit), and the names of the tests failing at that state. One-shot and
non-success runs are listed in the summary (they are the yield metric's
denominator), not in the harvest file.

**Postconditions:** every harvest record's fix diff, applied to its buggy
state, reproduces the passing state byte-identically (verified during
harvest, same discipline as `corpus/fetch.py`).

### Function: screen.py (CLI)

```
python factory/screen.py --harvest factory/pilot/harvest.jsonl \
                         --out factory/pilot/screen.jsonl
```

**Purpose:** Record the human screen. Iterates over unscreened harvest
records; for each, prints task statement, buggy solution, failing test
names (oracle info, shown to the screener only), and fix diff; prompts
for: `nl_visible` (y/n — detectable from task statement + code alone,
without seeing tests), `interest` (trivial / moderate / subtle), and a
free-text note. Append-only, resumable, same conventions as
`corpus/curate.py` (skip writes nothing; last line wins).

## Data Structures

### Harvest record (one line of harvest.jsonl)

```json
{
  "bug_id": "t3-claude__gpt-mini",
  "task_id": "t3-claude",
  "generator_model": "anthropic/claude-sonnet-4-6",
  "implementer_model": "openai/gpt-5.4-mini",
  "buggy_sha": "a1b2c3d", "fix_sha": "d4e5f6a",
  "iterations_total": 5, "buggy_iteration": 4,
  "failing_tests": ["test_handles_empty_window"],
  "fix_diff_lines": 7
}
```

(Buggy file content and diffs live in the run dirs; the record carries
pointers and metadata. `factory/pilot/` including run dirs is committed —
pilot scale makes this small, and the trajectories are the publishable
artifact.)

### Screen record (one line of screen.jsonl)

```json
{"bug_id": "t3-claude__gpt-mini", "nl_visible": true,
 "interest": "moderate", "note": "window bound off by one; statement says inclusive",
 "decided_at": "2026-06-11T..."}
```

## Pilot Design and Exit Criteria

Roster (recorded, not load-bearing): 2 generator models from different
families × 6 tasks each; each coherent task implemented by up to 3
implementer models spanning strength tiers (frontier / mid / weak),
budget-permitting, chosen at run time from OpenRouter and pinned in the
metadata. Implementer strength variation is deliberate: if frontier
models one-shot everything, the factory needs weaker implementers or
harder tasks — the pilot must say which lever matters.

The pilot answers, with numbers committed in `factory/pilot/SUMMARY.md`:

1. **Coherence rate** — gated bundles / generation attempts, per generator.
2. **One-shot rate** per implementer tier (kills or shapes the factory).
3. **Yield** — qualifying trajectories / started trajectories.
4. **NL-visibility pass rate** — the factory's usable-bug fraction and
   Scott's screening workload estimate for production scale.
5. **Interest distribution** — trivial bugs are a warning sign.
6. **Cost per usable bug** — tokens and dollars, extrapolated to N=200.
7. **Go/no-go recommendation** with the above as evidence.

No acceptance thresholds are pre-committed — this is a measurement, not a
gate. The go/no-go argument happens against the numbers.

## Acceptance Criteria

### Happy path

1. `generate.py` rejects a vacuous suite (passes against the stub), an
   unsatisfiable suite (reference fails), and a nondeterministic suite
   (flaky on double-run), each with the reason recorded; accepts a bundle
   passing all three gates.
2. `implement.py` produces a git history with initial commit + one commit
   per iteration, `meta.jsonl` consistent with it, and stops on first
   all-pass.
3. A model response attempting to modify tests does not alter the test
   files used for any test run.
4. `harvest.py` emits records only for success-with-≥2-commits runs, and
   every emitted fix diff round-trips (buggy + diff = passing,
   byte-identical).
5. `screen.py` resumes after quit showing only unscreened bugs.

### Error handling

6. Suite timeout during the gate or the loop is recorded as a failed run
   of that suite (gate reject / iteration test-failure), not a crash.
7. Unparseable implementer output: one format-reminder retry, then
   outcome `aborted` recorded in `meta.jsonl`; exit 0 (aborts are data).
8. API failure after 3 retries: non-zero exit naming model and call site;
   partial outputs already written remain valid.

### Edge cases

9. Implementer passes on iteration 1 → outcome `success`, zero harvest
   records, counted in the one-shot rate.
10. Implementer never passes within `--max-iters` → outcome `exhausted`,
    no harvest record, counted in yield's denominator.
11. A generated suite that imports `solution.py` at module level still
    gates correctly against the NotImplementedError stub (collection
    errors count as failures, not crashes).

## Dependencies

- OpenRouter account + `OPENROUTER_API_KEY` (the repo's standard API
  surface, PLAN.md).
- `pytest`, `git` on PATH; Python ≥ 3.11. (`pytest` is the first
  third-party dependency in the repo; it runs the *generated* suites,
  not the repo's own tooling, and readers replicating the factory need
  it anyway.)
- No dependency on `corpus/` (mined arm) or any Phase 2 code.

## Constraints and Limitations

- **Sandboxing is best-effort at pilot scale:** generated code and tests
  run in a subprocess in a temp dir with a timeout, no further isolation.
  Acceptable for ~12 trajectories of generated-from-scratch code; a
  production factory spec must revisit (container or at least
  no-network).
- Non-agentic discipline applies to the factory itself: pinned prompts,
  single completions, full transcripts committed. The *loop* is scripted
  control flow, not model agency.
- Trajectories are samples, not replays: temperature > 0, so reruns
  yield different bugs. Committed transcripts are the record; nothing
  downstream assumes regenerability.
- Known population caveat (carried to any factory arm): these are bugs
  models make on synthetic self-contained tasks, reviewed with the spec
  available — a disclosed, different framing from the mined arm. The
  two-arm agreement check is the mitigation (design discussion,
  2026-06-10).

## Open Questions

- [ ] Pilot roster: exact generator and implementer model IDs (pick at
      run time from OpenRouter availability; record in metadata).
- [ ] Whether `task.md` difficulty needs steering in the generator prompt
      (e.g., "must plausibly take an expert 30–60 minutes") — first
      generation round will show.

## References

- `docs/PLAN.md` — corpus phase; planted-bug open question (this is its
  answer-in-progress); API surface.
- `specs/proposed/corpus.md` — the mined arm (feature_001, under
  revision after methodology review).
- `reviews/specs/corpus-2026-06-10-gpt-5.5.md` — findings #1/#7
  (population narrowing, second arm), #9 (contamination) motivate the
  factory.
- `analysis/power_sim.py` + results — why N≈150–300 matters.
