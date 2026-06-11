# Methodology review: bug-factory micro-pilot spec

You are an external referee for a research project (you previously
reviewed its mined-corpus spec; this is a different feature). The project
tests two hypotheses about multi-model code review (H1 diversity bonus vs
compute-matched self-ensemble; H2 point-don't-explain for weak models).
The full design document and the specification under review are inlined.

The artifact under review specs a ~12-trajectory MICRO-PILOT of a "bug
factory": generator model produces task + test suite + reference solution;
implementer model works a scripted code-test-debug loop committing each
iteration; the last failing state before green is harvested as a
(bug, answer-key) pair. The pilot measures yield/quality/cost to decide
whether a factory arm (N≈150-300) joins the corpus.

Attack the pilot's DESIGN, in priority order:
1. Will the seven pilot metrics actually support the go/no-go decision, or
   is something missing that we'd wish we'd measured?
2. The oracle-vs-contract split (tests are ground truth; reviewers see
   only task statement + code; human NL-visibility screen bridges the
   gap) — does it hold up? What breaks it?
3. The harvest rule (last failing state only) — what does it bias the bug
   population toward, and does the pilot measure that bias?
4. Coherence gates (suite fails on stub, passes reference twice) — what
   bad bundles still get through?
5. Anything that would make the eventual factory-arm data, or the blog
   post about the factory, attackable.

Out of scope: code-level interface details, CLI ergonomics, the mined-arm
spec, general restatement.

Output: numbered findings with severity (BLOCKING / IMPORTANT / MINOR),
what/why/concrete change. End with verdict: APPROVE /
APPROVE-WITH-CHANGES / NEEDS-REVISION and a one-paragraph biggest-risk
summary.

---

# Document 1: docs/PLAN.md (design context)

# Review Diversity — Plan

v1.1 — 2026-06-10 (amended after methodology review and power simulation;
see reviews/specs/corpus-2026-06-10-gpt-5.5.md and analysis/power_sim.py)

## Purpose

Gather publishable evidence for two observations from months of multi-model
code review practice, and write them up as a blog post backed by a public,
reproducible experiment repo.

**H1 (diversity bonus).** A panel of diverse models reviewing the same code
finds more real bugs than the same number of samples from the single best
model. The compute-matched control is load-bearing: "more models find more
bugs" is trivially true of more samples from anything; the claim worth
publishing is that *heterogeneity itself* contributes beyond sample count.

**H2 (point, don't explain).** Less-capable models perform better when asked
only to point at suspicious locations (file:line, no justification) than when
asked to produce a full explanatory review. Two distinct versions, both worth
measuring: point-only raises *recall* (they see bugs they fail to articulate),
or it raises *precision* (forced justification drags confabulated findings in
with real ones). The precision story is the more novel claim if it holds.

## Why all-new data

Historical review data exists (248 completed reviews, 90 multi-model jobs in
claude_hub, 2026-03 through 2026-04) but is unusable as primary evidence:
prompt templates and review types drifted over the period, bare model aliases
("claude", "gemini") pointed at different versions at different times, the
reviews were agentic (model browsed the repo, so inputs aren't strictly
reproducible), and the synthesis columns that would have captured
finding-overlap were never populated. Historical data may appear in the
writeup as motivating anecdote only. Additionally: work systems contribute
*casual observation only* — no data from work may be used in this project.
All experiment data is generated fresh, on personal infrastructure or
directly against provider APIs. Most of the observation history predates
formal tracking on either system anyway.

## Design principles

1. **Standalone and public.** The experiment lives in this repo with no
   dependency on local infrastructure (claude-hub, llm-dispatch, Postgres).
   A reader with one API key and the repo can rerun everything. Local
   infrastructure may *drive* runs but nothing in the repo knows about it.
2. **Non-agentic, fully pinned.** Reviews are plain API calls with file
   content inlined into the prompt. Model IDs (fully versioned), prompts,
   temperature, and target commit SHAs are all committed. Every condition
   sees byte-identical input. (This deliberately diverges from local agentic
   review practice; the writeup says so.)
3. **Within-subject everywhere.** One bug corpus; every condition runs
   against every bug. All comparisons are paired per-bug (McNemar-style),
   which buys statistical power a 30–50 bug corpus couldn't otherwise
   support.
4. **Results are data in the repo.** Raw model outputs and scored results
   are committed as JSONL, so readers can rerun the analysis for free and
   only pay API costs to rerun collection. No SQLite (and locally,
   structured data mirrors to claude_hub Postgres, per infrastructure
   policy).

## Corpus

Two arms, analyzed separately with a cross-arm agreement check:

**Mined arm** (spec: `specs/proposed/corpus.md`). Real bugs from public
OSS repos: mine small, single-concern fix commits; the parent commit is
the buggy state. The answer key is **curator-recorded bug-location spans**
— fix hunks are evidence for that judgment, not the key itself, because
bugs are often repaired at a guard or caller rather than where the defect
lives. Corpus is a committed list of pinned tuples plus per-file SHA-256
checksums plus a fetch script — fully reconstructible and verifiable from
public data.

Target: 30–50 bugs after filtering — the ecological anchor. The filter is
the long pole and is manual: each candidate must be **detectable by
reading the code** (not only observable via tests or runtime behavior),
small enough to inline (single file or a small set), and genuinely a bug
(not a refactor labeled "fix"). Each accept also records a bug-type tag
for stratified reporting.

**Factory arm** (pilot spec: `specs/proposed/bug-factory-pilot.md`,
go/no-go pending pilot). Bugs harvested from implementer-model debugging
trajectories on generated tasks: a generator model produces task + test
suite + reference solution; an implementer works a scripted
code–test–debug loop with a commit per iteration; the last failing state
before green is a bug with an exact, by-construction answer key. Zero
contamination, unbounded N (this is where the power for H1 and the H2
interaction comes from, if the pilot passes), bugs that are real model
mistakes rather than planted ones. Population caveat (bugs models make on
synthetic tasks, reviewed with the task statement available) is disclosed
and checked via cross-arm agreement.

Two corpus risks to manage explicitly:

- **Contamination.** Old public fix commits are plausibly in training data;
  a model may "remember" the bug rather than find it. Mitigation: prefer
  commits from 2026 (post-cutoff for most of the roster), record commit
  dates, and analyze for a recency effect rather than pretending the risk
  away.
- **Saturation.** If strong models find nearly everything, every condition
  hits the ceiling and the comparisons flatten (model-collaboration-study
  hit exactly this with BFCL). The pilot checks for this; if best-model
  solo recall exceeds ~80%, recruit harder bugs before scaling up.

## Conditions

Crossed over the same corpus:

- **Ensemble structure** (H1): cross-lineage panel of k models (distinct
  family trees) vs. k independent samples of the best single model, at
  matched call count. k = 3 initially. "Diversity" in practice converged
  on *lineage* diversity; the claim is about family trees, not
  checkpoints.
- **Lineage gradation** (H1, candidate cell): an in-family panel (k
  distinct models from one family, e.g. three Claude variants) sits
  between self-ensemble and cross-lineage panel. Scott's speculation: a
  smaller-but-nonzero bonus, with "very small" deserving considerable
  prior weight. Include if pilot cost allows; estimation framing.
  "Best model" is pre-registered from external benchmarks before any
  collection — never selected on this experiment's own data (winner's-curse
  guard). Sampling parameters, seeds where supported, and provider routing
  metadata are pinned/recorded so the self-ensemble is genuinely
  compute-matched.
- **Prompt variant** (H2): point-only ("list file:line of anything that
  looks wrong; no explanations") vs. standard explanatory review.
- **Model tier** (H2): weak tier (e.g. kimi, glm, grok-fast class) vs.
  strong tier (frontier Claude / GPT / Gemini). Exact roster pinned at
  harness-build time.

H1 runs with the explanatory prompt at the strong tier. H2 is the 2×2 of
prompt variant × tier. Shared cells run once and serve both analyses.

## Scoring

- **Both prompt variants emit the same machine-readable location format**
  (file:line-range list), with the explanatory variant adding a rationale
  field per location. This kills the extraction confound: if explanatory
  output went through a model extraction step and point-only didn't,
  extraction errors could manufacture a point-only advantage. A pinned
  extraction prompt remains as fallback for malformed outputs only, with
  extraction-failure rates reported per condition.
- **Scoring is programmatic** against the answer key: a pointed location
  is a hit if it overlaps (or lands within a few lines of) a curated bug
  span (mined arm) or the harvested fix's span (factory arm). No judge.
- **Novel pointers** (locations outside any answer-key span) are not
  auto-scored as false positives — the answer key only knows about the
  curated bug. Adjudication policy is an open decision (full blinded human
  adjudication vs. capped claims + exploratory precision framing); until
  it's made, precision is provisionally an exploratory metric. Confirmed
  -real novel findings are reported separately either way.

## Analysis

Pre-registered claim structure (from the power simulation,
`analysis/power_sim.py` — run before any collection):

- **Confirmatory: H2 main effect at the weak tier** (point-only vs.
  explanatory recall). Well-powered at the planned corpus size (≈0.87 at
  N=50 for a +15pp effect).
- **Estimation framing: H1 and the H2 interaction.** Union-level paired
  tests are underpowered at any feasible mined-arm N (e.g., 0.16 power at
  N=50 for a +10pp panel advantage); these are reported as estimates with
  bootstrapped CIs — union-recall curves, overlap matrices, interaction
  point estimates — upgradeable to confirmatory tests only if
  pilot-estimated parameters say the power exists (factory arm scale
  and/or per-sample analysis).
- **Primary uncertainty estimates** come from a mixed-effects logistic
  model (or bootstrap clustered by bug and repo) over per-sample
  outcomes — this uses all k×N observations rather than N collapsed
  unions. Per-bug McNemar-style tests are reported as a simple robustness
  check, not the primary analysis.
- H1 descriptives: union-recall curves (recall vs. number of reviews
  pooled) for diverse panel vs. self-ensemble; overlap matrix showing
  which models contribute unique catches.
- H2 descriptives: per-bug paired recall (and provisionally-exploratory
  precision), point-only vs. explanatory, within each tier; cross-arm
  agreement check between mined and factory corpora.
- Contamination sensitivity: recency analysis over commit dates, repo
  popularity, and model release dates; factory-arm bugs are the
  contamination-free comparison set.

## Relationship to model-collaboration-study

Same parent question ("when does heterogeneous multi-model collaboration
beat the best single model at matched compute?"), much narrower probe: code
review domain, real-bug corpus, weeks not months, publishable as a blog
post. Deliberately does *not* reuse the study's executor/IR — standaloneness
is the point. The compute-matched-baseline discipline is inherited from the
study's design; findings here feed back as input to it.

## Repo shape

```
corpus/    bug tuples + fetch script + curation notes
prompts/   review and extraction prompts, plain text
run.py     collection; --smoke runs ~3 bugs × 2 models for pennies
score.py   programmatic scoring against fix hunks
analyze.py figures and paired tests
results/   committed JSONL: raw outputs + scored results
```

API surface: OpenRouter by default (one key covers the whole roster for
readers); native APIs as fallback if routing variance becomes a problem.

## Phases

1. **Corpus.** Two tracks: (a) mined arm — mining script + manual
   curation pass; exit: 30–50 vetted bugs committed. (b) factory pilot —
   ~12 trajectories; exit: go/no-go on the factory arm with measured
   yield, quality, and cost. (Curation remains the long pole — budget
   accordingly.)
2. **Harness.** run.py / score.py with --smoke mode. Exit: smoke run green
   end-to-end on 3 bugs × 2 models.
3. **Pilot.** ~10 bugs, full condition grid. Exit: saturation check
   passed, cost-per-cell known, scoring spot-checked by hand, **and
   power_sim.py re-run with pilot-estimated parameters** (base rates,
   bug-difficulty variance) to finalize corpus sizes and confirm the
   claim structure.
4. **Collection.** Full corpus × full grid. Results committed.
5. **Analysis + writeup.** analyze.py figures; results posts; repo made
   public and linked. (Posting starts earlier: the design + power post
   and the factory-pilot post precede collection — see
   docs/posts/.)

Each phase gets a spec in `specs/` before implementation, per dev-workflow.

## Open questions

- Final model roster and exact pinned IDs (decide at phase 2; "best
  model" for H1 pre-registered from external benchmarks).
- k for the panel (3 vs 5) — decide after pilot cost data.
- ~~Blog venue~~ — resolved 2026-06-10:
  https://writingcommitmentdevice.substack.com/.
- Agentic-review arm: models browsing the repo (what Scott actually relies
  on operationally) tested as its own arm against the same corpus,
  separate from the non-agentic core. More moving parts; future scope,
  worth mentioning in the writeup.
- Novel-pointer adjudication policy (full blinded human adjudication vs.
  capped claims + exploratory precision) — decides the precision metric's
  status and the collection-phase human workload.
- Contamination tightening before analysis (re-review partial on finding
  #9): record roster models' stated training cutoffs at roster-pinning
  time and pre-define the exclusion rule for possibly-known commits in
  the sensitivity analysis.
- Factory arm go/no-go — pending the feature_002 pilot.
- Write a repeatable, overtly Bayesian formulation of the power analysis
  (equivalent results, better fit to Scott's thinking) for reuse on
  future experiments. Not blocking; verified frequentist version stands
  (Scott worked through it 2026-06-11).

---

# Document 2: specs/proposed/bug-factory-pilot.md (under review)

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
