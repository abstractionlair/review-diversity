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
