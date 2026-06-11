# Re-review: bug-factory pilot spec v1.1 (revision response check)

You previously reviewed this spec (v1.0) as methodology referee: verdict
NEEDS-REVISION, 10 findings (inlined below as Document 1). The spec was
revised to v1.1 (Document 2; its Changelog maps changes to your findings).

NARROW re-review: for each of your 10 findings, judge RESOLVED /
ADEQUATELY-DISPOSITIONED / PARTIAL / UNADDRESSED with a one-line note, in
a table. Then list any NEW blocking-severity problem introduced by the
revision itself (blocking only). Verdict: APPROVE / APPROVE-WITH-CHANGES /
NEEDS-REVISION, where APPROVE means the pilot may be built and run.

---

# Document 1: your prior review (v1.0)

---
artifact: specs/proposed/bug-factory-pilot.md (v1.0)
review_type: methodology (referee framing per .workflow/config.json)
reviewer_model: gpt-5.5 (codex-cli 0.139.0, xhigh, read-only, ephemeral)
date: 2026-06-11
prompt: reviews/specs/bug-factory-pilot-2026-06-11-gpt-5.5-prompt.md
verdict: NEEDS-REVISION (10 findings: 2 blocking, 6 important, 2 minor)
---

1. **BLOCKING: Missing “review detectability” metric**
   
   **What:** The seven metrics tell you whether the factory produces passing/failing trajectories, but not whether the resulting bugs are useful for the actual experiment.

   **Why:** The go/no-go is for a corpus supporting H1/H2. A usable factory bug must be detectable by reviewers at a nontrivial but non-saturated rate. NL-visibility and “interest” are proxies, but they do not measure whether target review models can actually find the bug, whether strong models saturate, or whether weak point-only behavior differs.

   **Concrete change:** Add a tiny review smoke test on harvested bugs before go/no-go: e.g. 2-3 reviewer models, both prompt variants where relevant, scored against the harvested span. Report baseline recall, ceiling risk, malformed-output rate, and false/novel pointer load. This can be explicitly exploratory, but it is load-bearing for the factory-arm decision.

2. **BLOCKING: Human NL-visibility screen is too hindsight-contaminated**

   **What:** `screen.py` shows the screener failing test names and fix diff before asking whether the bug is detectable from task statement + code alone.

   **Why:** That makes the key bridge in the oracle-vs-contract split vulnerable. Once the screener has seen the fix or failing test name, “detectable from NL” is no longer a clean judgment. This will be easy to attack in the blog post.

   **Concrete change:** Make screening two-stage and append-only: first show only `task.md` + buggy `solution.py` and require the screener to mark suspected bug span and expected behavior; only then reveal failing tests/fix and record whether the original judgment matched. Keep the current full-context note as a second-stage adjudication field.

3. **IMPORTANT: Last-failing-only harvest biases toward shallow, near-miss bugs**

   **What:** Harvesting only the final failing state selects the bug closest to a passing implementation.

   **Why:** This likely overrepresents off-by-one fixes, missing edge cases, small guard changes, typo-level API mismatches, and “one hidden case left” bugs. It underrepresents architectural mistakes, wrong algorithms, multi-location defects, and bugs reviewers might catch before tests isolate them. The current pilot records `fix_diff_lines` and `interest`, but not enough to quantify this bias.

   **Concrete change:** Add bias metrics: failing-test count at harvested state, patch size, touched span count, bug-type tag, whether the fix is local vs structural, number of prior failing iterations, and whether earlier commits contained qualitatively different bugs. For the pilot, sample-review one earlier failing state per successful trajectory to estimate how much last-failing harvest narrows the distribution.

4. **IMPORTANT: Coherence gates still admit underspecified or test-defined tasks**

   **What:** Stub-fails/reference-passes-twice catches vacuous, broken, and flaky suites, but not suites whose behavior is arbitrary relative to the natural-language task.

   **Why:** The eventual reviewer sees task statement + code, not tests. If the tests define behavior absent from `task.md`, then “bug” becomes hidden-test compliance, not code review. The human screen mitigates this only after generation and with potential hindsight bias.

   **Concrete change:** Add a generation/gating requirement that every tested behavioral edge case must be stated in `task.md`. In the pilot summary, record a “contract completeness” screen separate from bug visibility: whether the failing test expectation is explicitly entailed, reasonably implied, or absent from the NL statement.

5. **IMPORTANT: Answer-key span quality is underspecified**

   **What:** The factory key is “final diff span,” but the plan already recognizes that fix hunks are not always bug locations.

   **Why:** Even in synthetic tasks, a valid reviewer may point to the decision point, invariant violation, caller, or missing helper rather than the exact final patch lines. If scoring uses only fix diff overlap, factory-arm recall can be artificially low or prompt-dependent.

   **Concrete change:** During screening, require a curated acceptable bug-location span set, not just the fix diff. Store `primary_bug_span`, `acceptable_spans`, and `fix_span`. Use the final diff as evidence, not the sole key.

6. **IMPORTANT: No metric for duplicate/task-template collapse**

   **What:** The pilot can pass yield/cost while producing many near-duplicate bugs.

   **Why:** A factory arm of N≈150-300 is only useful if it has enough diversity in task domains, data structures, bug types, and failure modes. Generated tasks often collapse into common patterns: parsing, sliding windows, dates, sorting, cache invalidation, etc.

   **Concrete change:** Add uniqueness/diversity metrics: task-domain tag, bug-type tag, code-size bucket, fix-size bucket, and near-duplicate notes. For go/no-go, report whether usable bugs are materially distinct, not only how many were produced.

7. **IMPORTANT: Multi-bug intermediate states are not measured**

   **What:** The spec defers bisecting multi-bug states, but the pilot does not measure how often harvested last-failing states still contain multiple independent bugs.

   **Why:** The final failing state can still have several latent defects masked by the first repaired failing test. Review scoring assumes one known bug; untracked additional defects create ambiguous “false positives” and weaken precision analysis.

   **Concrete change:** For each harvested bug, run a quick human or scripted check: does the fix plausibly address exactly one behavioral defect? Record `single_bug_likely: yes/no/unclear`. Optionally require the final diff to correspond to one failing-test cluster for pilot inclusion.

8. **IMPORTANT: Factory population may be contaminated by generator/implementer artifacts**

   **What:** Bugs are “zero contamination” in the public-data sense, but not necessarily independent of model priors or prompt artifacts.

   **Why:** If the same model family generates tasks, writes reference solutions, implements buggy solutions, and later reviews them, the corpus may reward or punish family-specific idioms. Also, generated tasks may contain telltale structures that make bugs unlike real review targets.

   **Concrete change:** Record generator/implementer/reviewer family overlaps and predefine a sensitivity analysis excluding same-family reviewer cases. In the pilot, report bug yield and reviewability by generator and implementer family, not just aggregate totals.

9. **MINOR: “No acceptance thresholds” weakens the go/no-go**

   **What:** The spec says the recommendation happens against the numbers, with no precommitted thresholds.

   **Why:** That invites post-hoc rationalization. For a pilot, exact hard gates are unnecessary, but the blog post will be stronger if the decision rule is legible before seeing results.

   **Concrete change:** Predefine soft decision bands. Example: proceed if usable-bug cost is tolerable, NL-visible rate is high enough, duplicate/trivial rate is low, and review-smoke recall is neither floor nor ceiling. Label them as decision guidance, not statistical thresholds.

10. **MINOR: Sandboxing is attackable even for a pilot**

   **What:** Generated tests and code run with only subprocess timeout isolation.

   **Why:** The artifact is intended to be public and reproducible. Even if the code is model-generated from scratch, publishing a method that runs generated code without no-network/filesystem containment is an avoidable criticism.

   **Concrete change:** For the pilot, at least document and enforce a restricted temp working directory, no inherited secrets in env, and no network if practical. For production, make container/no-network isolation a prerequisite, not merely a revisit.

**Verdict: NEEDS-REVISION**

The biggest risk is that the pilot currently measures whether the factory can produce cheap failing-then-passing trajectories, but not whether those trajectories become a valid review corpus. The oracle-vs-contract bridge is especially fragile: if hidden tests define the bug, or if human visibility screening is contaminated by seeing the fix, the factory arm becomes easy to dismiss as synthetic test-chasing rather than code review. Add clean blinded screening, curated answer-key spans, diversity/bias metrics, and a small reviewer smoke test before using pilot results for go/no-go.
---

# Document 2: specs/proposed/bug-factory-pilot.md v1.1

# Specification: Bug Factory Micro-Pilot

**Feature ID:** feature_002
**Version:** 1.1
**Status:** Draft (revised per methodology review)
**Created:** 2026-06-10
**Revised:** 2026-06-11 — see Changelog
**Author:** spec-writer (Claude), with Scott
**Source:** docs/PLAN.md (corpus phase, factory arm); 2026-06-10 design
discussion; reviews/specs/bug-factory-pilot-2026-06-11-gpt-5.5.md

## Overview

The bug factory generates corpus bugs by construction instead of mining:
a **generator** model produces a coding task (natural-language statement +
test suite + reference solution); an **implementer** model works the task
in a scripted code–test–debug loop with a git commit per iteration. When a
trajectory takes multiple commits to reach green, the last failing state
is a buggy program and the final diff is its fix — a (bug, answer-key)
pair with exact ground truth, zero public-data contamination (the code
never existed publicly), and bugs that are *real model mistakes*, not
planted ones.

This spec covers a **micro-pilot only** (~12 trajectories): enough to
measure not just whether the factory produces cheap failing-then-passing
trajectories, but whether those trajectories become a *valid review
corpus* — the distinction the methodology review correctly forced.
Uncertain usefulness is the premise; the pilot is designed to resolve it
cheaply and legibly.

Key design split (from discussion): the test suite is the **oracle** —
ground truth is suite state, definitionally — but not the **reviewer's
contract**. Reviewers (in the eventual experiment) see the task statement
and code only. The bridge between oracle and contract is a **two-stage
blinded human screen** (below): the screener judges detectability *before*
seeing the oracle's answer, which is what makes the judgment defensible.

## Feature Scope

### Included

- `factory/generate.py` — produce and coherence-gate task bundles.
- `factory/implement.py` — run the scripted implement-test-commit loop.
- `factory/harvest.py` — extract (buggy state, fix diff, failing tests)
  plus bias-probe states from qualifying trajectories.
- `factory/screen.py` — two-stage blinded human screening with
  answer-key span capture.
- `factory/smoke_review.py` — minimal reviewer smoke test over screened
  bugs (2–3 models × both prompt variants, scored against screener
  spans). Explicitly exploratory; prompts are throwaway prototypes for
  Phase 2, pinned and committed like everything else.
- `factory/pilot/` — committed pilot outputs: trajectory metadata,
  harvest records, screen verdicts, smoke-review results, cost
  accounting, and `SUMMARY.md` with the pilot metrics and go/no-go
  recommendation against the pre-stated decision bands.

### Excluded (Not in This Feature)

- Production-scale generation, the full generator × implementer
  round-robin grid, and integration with `corpus/` formats.
- Bisecting multi-bug intermediate states (but see the `single_bug_likely`
  screen field and the bias probe, which *measure* the problem this
  defers).
- The Phase 2 harness proper (`run.py`/`score.py`) — `smoke_review.py` is
  a deliberately small prototype, not the real thing.
- Mined-arm corpus work (feature_001).

### Deferred

- Recovering additional bugs per trajectory via per-commit test-result
  bisection.
- Container-grade sandboxing (a stated *prerequisite* for the production
  factory, not part of the pilot — see Constraints).

## User/System Perspective

Scott runs four commands (generate, implement, harvest, smoke-review) and
does the two-stage screening pass (~minutes per bug). The pilot directory
then answers, with committed numbers, whether a factory arm can produce a
review corpus worth having: yield, blinded detectability, bug diversity
and depth, reviewer-smoke recall away from floor and ceiling, and cost.

## Value Delivered

Resolves the factory's uncertain usefulness for the price of ~12 short
model trajectories plus a small smoke review. Also a standalone
publishable artifact regardless of go/no-go: the method, the blinded
screening design, and the measured biases are the factory post.

## Interface Contract

Python ≥ 3.11. Model calls go through OpenRouter (`OPENROUTER_API_KEY`);
stdlib HTTP only; `pytest` and `git` on PATH. All prompts are committed
files under `factory/prompts/`; all calls are non-agentic single
completions with pinned model IDs and temperature recorded per call.
Every script exits 0 on success, non-zero on failure.

**Sandbox rules (all suite executions, gate and loop):** run in a fresh
temp working directory; subprocess environment stripped to a minimal
allowlist (PATH, HOME pointed at the temp dir — no inherited secrets, no
OPENROUTER_API_KEY); per-suite timeout (default 60 s); best-effort
network denial where available (`unshare -n` if usable, else documented
residual risk). Production containment is a go-decision prerequisite.

### Function: generate.py (CLI)

```
python factory/generate.py --model <openrouter-model-id> --n 6 \
                           --out factory/pilot/tasks [--temp 0.8]
```

**Purpose:** Produce task bundles and apply the coherence gate.

**Behavior:** For each of `--n` attempts, one generation call requests a
bundle: `task.md` (NL statement), `tests/test_task.py`, `reference.py`.
The generator prompt **requires that every behavioral edge case the tests
exercise be stated in `task.md`** (the contract-completeness requirement;
compliance is *measured* at screening, not trusted). Each bundle is
gated, under the sandbox rules:

1. Suite runs and **fails** against a trivial stub (every function/class
   in `reference.py`'s public surface replaced by `raise
   NotImplementedError`) — rejects vacuous suites.
2. Suite runs and **passes** against `reference.py` — rejects
   unsatisfiable or broken suites.
3. Suite passes against `reference.py` **twice** — rejects
   nondeterministic suites.

Gated bundles land in `--out/<task-id>/`; rejected bundles land in
`--out/_rejected/<task-id>/` with the failure reason in `gate.json`. Raw
generation transcripts are saved alongside either way.

**Returns:** Summary: `N requested, K coherent, reject reasons`.
Coherence rate is a pilot metric — rejects are data, not errors.

**Raises (non-zero exit):** API errors after 3 retries with backoff →
exit 1. Missing `OPENROUTER_API_KEY` → exit 2.

### Function: implement.py (CLI)

```
python factory/implement.py --task factory/pilot/tasks/t3-gen/ \
                            --model <openrouter-model-id> \
                            --out factory/pilot/runs [--max-iters 8] [--temp 0.7]
```

**Purpose:** The scripted code–test–debug loop.

**Behavior:** Creates `--out/<run-id>/` containing a fresh git repo with
`task.md` and `tests/` committed as the initial commit. Tests are
**read-only to the model**: the implementer prompt contains task.md, the
test files, the current `solution.py` (empty on iteration 1), and the
previous iteration's pytest output; the model returns the complete new
`solution.py` and nothing else. Each iteration: write file → run suite
(sandboxed) → `git commit` (message records iteration and pass/fail
counts) → stop on all-pass or `--max-iters`.

**Returns:** `meta.jsonl`, one line per iteration: commit SHA, tests
passed/failed (names), wall time, token counts, model ID, temperature.
Final line records outcome: `success` | `exhausted` | `aborted`.

**Raises (non-zero exit):** Unparseable model output → one
format-reminder retry, then outcome `aborted` (recorded; aborts are
data). API errors as in generate.py.

**Postconditions:** one commit per iteration plus the initial commit;
test files byte-identical to the bundle's in every commit (the loop
re-copies tests from the bundle before each run and fails loudly on any
attempted test modification).

### Function: harvest.py (CLI)

```
python factory/harvest.py --runs factory/pilot/runs \
                          --out factory/pilot/harvest.jsonl
```

**Purpose:** Extract (bug, fix) pairs plus bias probes.

**Behavior:** A run qualifies iff outcome is `success` with ≥ 2 solution
commits. For each qualifying run, emit:

- One **primary** Harvest record for the last failing commit: buggy
  `solution.py`, fix diff (last failing → first passing), names of
  failing tests, plus bias metrics: `failing_test_count`,
  `prior_failing_iterations`, `fix_diff_lines`, `fix_hunk_count`.
- One **bias-probe** record (`probe: true`) for the *earliest* failing
  commit with a strictly different failing-test set than the primary, if
  one exists. Probes go through the same screening; comparing probes to
  primaries estimates how much last-failing harvesting narrows the bug
  distribution (the shallow-bug bias question). Probes are pilot
  measurement only, never corpus candidates.

**Postconditions:** every primary record's fix diff round-trips (buggy +
diff = passing state, byte-identical), same discipline as
`corpus/fetch.py`.

### Function: screen.py (CLI) — two-stage blinded screen

```
python factory/screen.py --harvest factory/pilot/harvest.jsonl \
                         --out factory/pilot/screen.jsonl
```

Iterates over unscreened records; append-only and resumable (skip writes
nothing; last line wins).

**Stage 1 — blind.** Shows ONLY `task.md` + buggy `solution.py` (no
failing test names, no fix diff, no oracle information). Prompts for:

- `suspected_spans` — line ranges in the buggy solution where the
  screener believes a bug lives (compact syntax as in corpus/curate.py),
  or an explicit `none-found`.
- `expected_behavior_note` — one line: what the code should do that it
  appears not to.

**Stage 2 — reveal.** Shows failing test names and the fix diff. Prompts
for:

- `matched_oracle` ∈ {`yes`, `partial`, `no`} — did the stage-1 suspicion
  identify the actual bug?
- `nl_visible` (y/n) — knowing the answer, is the bug detectable from
  task statement + code alone? (Stage-1 blindness makes `matched_oracle`
  the hard evidence; this field records the screener's considered
  judgment for `no`-match cases — e.g., visible but missed vs. invisible
  in principle.)
- `contract_completeness` ∈ {`entailed`, `implied`, `absent`} — is the
  violated expectation explicitly stated in task.md, reasonably implied,
  or present only in the hidden tests?
- `bug_type` — same taxonomy as the mined arm (corpus/CURATION.md).
- `task_domain` — short free tag (e.g. `parsing`, `caching`,
  `date-handling`); feeds the diversity metric.
- `structural` ∈ {`local`, `structural`} — is the fix a local patch or a
  reshaping?
- `single_bug_likely` ∈ {`yes`, `no`, `unclear`} — does the fix plausibly
  address exactly one behavioral defect?
- `interest` ∈ {`trivial`, `moderate`, `subtle`} and a free note.

**Answer-key capture:** the record stores `screener_spans` (stage 1),
`fix_spans` (from the diff), and — where they differ and `matched_oracle`
≠ `no` — a stage-2 `acceptable_spans` reconciliation. The factory arm's
answer key is the curated span set, with the fix diff as evidence, same
principle as the mined arm.

### Function: smoke_review.py (CLI)

```
python factory/smoke_review.py --screen factory/pilot/screen.jsonl \
                               --models <id,id[,id]> \
                               --out factory/pilot/smoke.jsonl
```

**Purpose:** The load-bearing go/no-go input the v1.0 metrics missed: can
reviewers actually find these bugs at a non-floor, non-ceiling rate?

**Behavior:** For each screened primary bug with `matched_oracle` ≠ `no`
or `nl_visible` = true: send task.md + buggy solution to each model under
both prompt variants (point-only and explanatory, pinned files under
`factory/prompts/`), requesting the machine-readable location format from
PLAN.md's Scoring section. Score programmatically against the curated
span set (overlap or within ±3 lines). Emit per (bug, model, variant):
hit/miss, locations claimed, malformed-output flag, token counts.

**Reported:** recall per model × variant, malformed rate, mean claimed
locations (novel-pointer load proxy). Explicitly exploratory — no
hypothesis tests at pilot scale; this is instrument calibration.

## Data Structures

Harvest record (primary):

```json
{
  "bug_id": "t3-claude__gpt-mini",
  "probe": false,
  "task_id": "t3-claude",
  "generator_model": "anthropic/claude-sonnet-4-6",
  "implementer_model": "openai/gpt-5.4-mini",
  "buggy_sha": "a1b2c3d", "fix_sha": "d4e5f6a",
  "iterations_total": 5, "buggy_iteration": 4,
  "failing_tests": ["test_handles_empty_window"],
  "failing_test_count": 1, "prior_failing_iterations": 3,
  "fix_diff_lines": 7, "fix_hunk_count": 1
}
```

Screen record: `bug_id`, stage-1 fields (`suspected_spans`,
`expected_behavior_note`), stage-2 fields (`matched_oracle`,
`nl_visible`, `contract_completeness`, `bug_type`, `task_domain`,
`structural`, `single_bug_likely`, `interest`, `note`,
`acceptable_spans`), `decided_at`.

(Buggy file content and diffs live in the run dirs; records carry
pointers and metadata. `factory/pilot/` including run dirs is committed.)

## Pilot Design, Metrics, and Decision Bands

Roster: 2 generator models from different families × 6 tasks each; each
coherent task implemented by up to 3 implementer models spanning strength
tiers (frontier / mid / weak), chosen at run time and pinned in metadata.
Yield and reviewability are reported **per generator family and per
implementer family**, not just aggregate — family-specific artifacts are
a named risk, and same-family reviewer sensitivity exclusion is
predefined for the eventual factory arm.

`SUMMARY.md` reports:

1. **Coherence rate** per generator.
2. **One-shot rate** per implementer tier.
3. **Yield** — qualifying trajectories / started.
4. **Blinded detectability** — `matched_oracle` yes/partial rate (the
   defensible version of NL-visibility).
5. **Contract completeness** — entailed/implied/absent distribution
   (absent-rate is the oracle-vs-contract leak measure).
6. **Depth and bias** — interest and structural distributions;
   primary-vs-probe comparison (does last-failing harvesting
   systematically yield shallower bugs?); `single_bug_likely` rate.
7. **Diversity** — task_domain and bug_type distributions; near-duplicate
   count (screener-judged); the go/no-go cares about *materially
   distinct usable bugs*, not raw count.
8. **Smoke recall** — per model × variant; floor/ceiling check; malformed
   rate; claimed-location load.
9. **Cost per usable bug** — tokens and dollars, extrapolated to N=200.

**Decision bands (guidance, not statistical thresholds — pre-stated so
the go/no-go is legible rather than post-hoc):** lean GO if, roughly:
coherent-bundle rate ≥ 50%; multi-commit yield ≥ 30% on at least one
implementer tier; blinded detectability (`matched_oracle` ≥ partial)
≥ 60% of primaries; contract-completeness `absent` ≤ 20%; trivial-rate
≤ 50%; smoke recall within (10%, 90%) for at least one reviewer tier;
near-duplicates ≤ 30%; cost per usable bug ≤ $1. Lean NO-GO on material
failure of two or more bands. Single-band failures prompt a targeted
second mini-pilot (e.g., harder-task steering) rather than a verdict.

## Acceptance Criteria

### Happy path

1. `generate.py` rejects a vacuous suite, an unsatisfiable suite, and a
   flaky suite, each with reason recorded; accepts a bundle passing all
   three gates.
2. `implement.py` produces a git history with initial commit + one commit
   per iteration, `meta.jsonl` consistent with it, stopping on first
   all-pass.
3. A model response attempting to modify tests does not alter the test
   files used for any run.
4. `harvest.py` emits primaries only for success-with-≥2-commits runs;
   every fix diff round-trips; a probe is emitted iff an earlier failing
   commit has a different failing-test set.
5. `screen.py` enforces stage order: stage-2 information is never
   displayed before stage-1 fields are recorded; resumed sessions show
   only unscreened records.
6. `smoke_review.py` scores a pointed location as a hit iff it overlaps
   (±3 lines) the curated span set; malformed model output is flagged,
   not crashed on.

### Error handling

7. Suite timeout during gate or loop is recorded as a failure of that
   run, not a crash.
8. Unparseable implementer output: one retry, then `aborted` recorded;
   exit 0.
9. API failure after 3 retries: non-zero exit naming model and call
   site; partial outputs remain valid.
10. Subprocess environment for suite runs contains no `OPENROUTER_API_KEY`
    (asserted in tests).

### Edge cases

11. One-shot success → zero harvest records, counted in one-shot rate.
12. `exhausted` runs → no harvest record, counted in yield denominator.
13. A suite importing `solution.py` at module level gates correctly
    against the stub (collection errors count as failures).
14. A trajectory whose every failing commit has the same failing-test
    set emits a primary and no probe.

### Pilot exit (manual)

15. `SUMMARY.md` reports all nine metrics against the decision bands,
    with a written go/no-go recommendation.

## Dependencies

- OpenRouter account + key; `pytest`, `git`, Python ≥ 3.11.
- `corpus/CURATION.md` bug-type taxonomy (shared with mined arm).
- No dependency on Phase 2 code; `smoke_review.py` prompts are
  explicitly throwaway prototypes for it.

## Constraints and Limitations

- Sandboxing is best-effort at pilot scale (env-scrubbed subprocess,
  temp dir, timeout, network denial where available). **Container-grade
  isolation is a prerequisite for the production factory** — a GO
  recommendation must say so.
- Non-agentic discipline: pinned prompts, single completions, full
  transcripts committed. The loop is scripted control flow.
- Trajectories are samples, not replays (temperature > 0); committed
  transcripts are the record.
- Population caveat (bugs models make on synthetic tasks, reviewed with
  the spec available) is disclosed; the two-arm agreement check is the
  mitigation. Family-artifact contamination is measured per-family
  rather than assumed away.

## Open Questions

- [ ] Pilot roster: exact generator/implementer/smoke-reviewer model IDs
      (pick at run time, record in metadata; smoke reviewers should span
      a weak and a strong tier so the floor/ceiling check is informative
      for both H2 cells).
- [ ] Task difficulty steering in the generator prompt — first
      generation round will show whether it's needed.

## Changelog

**1.1 (2026-06-11)** — revisions from the GPT-5.5 methodology review
(`reviews/specs/bug-factory-pilot-2026-06-11-gpt-5.5.md`):

- Added `smoke_review.py` and the smoke-recall metric — the pilot now
  measures review-corpus validity, not just trajectory yield (finding
  #1, blocking).
- Screening redesigned as two-stage blinded: detectability judged before
  oracle reveal; `matched_oracle` is the hard evidence (finding #2,
  blocking). Stage 1 doubles as answer-key span capture (finding #5).
- Bias probe added: earliest distinct-failing-state per trajectory
  screened alongside primaries to quantify last-failing harvest bias
  (finding #3); bias metrics added to harvest records.
- Contract-completeness measured per bug (entailed/implied/absent) and
  required in the generator prompt (finding #4).
- Diversity metrics (task_domain, near-duplicates) and
  `single_bug_likely` added (findings #6, #7).
- Per-family reporting and predefined same-family sensitivity exclusion
  (finding #8).
- Soft decision bands pre-stated for a legible go/no-go (finding #9).
- Sandbox rules tightened and made testable (env scrub asserted, AC10);
  container isolation named a production prerequisite (finding #10).

**1.0 (2026-06-10)** — initial draft.

## References

- `docs/PLAN.md` — factory arm context; Scoring section (location
  format).
- `specs/doing/corpus.md` — the mined arm; shared span/taxonomy
  conventions.
- `reviews/specs/bug-factory-pilot-2026-06-11-gpt-5.5.md` — methodology
  review driving v1.1.
- `analysis/power_sim.py` — why factory-arm scale matters.
