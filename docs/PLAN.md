# Review Diversity — Plan

v1.3 — 2026-06-14 (hypotheses renumbered to match the post's order:
H1 author-reviewer independence, H2 panel diversity, H3 point-don't-explain;
goodness simplified to a single recall endpoint with FDR as a reported
companion — no fused score, no lexical order, no cost parameter; see
Scoring). Prior: v1.2 — 2026-06-12 (collection-as-atoms + composition,
anti-fishing block); v1.1 — 2026-06-10 (methodology review + power sim).

## Purpose

Gather publishable evidence for three observations from months of multi-model
code review practice, and write them up as a blog post backed by a public,
reproducible experiment repo. Numbering follows the post's narrative order
(the project's actual chronological development).

**H1 (author-reviewer independence).** A reviewer from a different lineage
than the code's author finds more real bugs than a reviewer of the same
lineage as the author — i.e. a model is worse at reviewing its own (or its
family's) output. This is the project's origin claim. It is distinct from H2:
H2 varies the reviewer-panel composition with the author held fixed; H1
varies the author-reviewer *relationship*. **Testable only on model-authored
code with known authorship** — the factory arm, not the OSS-mined arm (where
the author is human and every model reviewer is trivially ≠ author). So H1
depends entirely on the bug-generation arm succeeding.

**H2 (diversity bonus).** A panel of diverse (cross-lineage) models reviewing
the same code finds more real bugs than the same number of samples from the
single best model. The compute-matched control is load-bearing: "more models
find more bugs" is trivially true of more samples from anything; the claim
worth publishing is that *heterogeneity itself* contributes beyond sample
count.

**H3 (point, don't explain).** Less-capable models find more real bugs when
asked only to point at suspicious locations (file:line, no justification)
than when asked to produce a full explanatory review. Conjectured mechanism:
pointing turns review into pattern-matching, which weak models do better than
constructing a correct causal account of the defect. The companion FDR is
essential here — "pointing finds more bugs" must be shown against a
non-ballooning false-discovery rate, else it is just promiscuous flagging.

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
   A reader with one API key and the repo can rerun the committed pilots;
   the main experiment will meet the same bar when its artifacts land. Local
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

**Mined arm** (spec: `specs/done/corpus.md`). Real bugs from public
OSS repos: mine small, single-concern fix commits; the parent commit is
the buggy state. The answer key is **curator-recorded bug-location spans**
— fix hunks are evidence for that judgment, not the key itself, because
bugs are often repaired at a guard or caller rather than where the defect
lives. The corpus will be a committed list of pinned tuples plus per-file SHA-256
checksums plus a fetch script — fully reconstructible and verifiable from
public data. (Currently committed: ~330 uncurated candidates; curation is
the next step.)

Target: 30–50 bugs after filtering — the ecological anchor. The filter is
the long pole and is manual: each candidate must be **detectable by
reading the code** (not only observable via tests or runtime behavior),
small enough to inline (single file or a small set), and genuinely a bug
(not a refactor labeled "fix"). Each accept also records a bug-type tag
for stratified reporting.

**Factory arm** (pilot spec: `specs/done/bug-factory-pilot.md`,
go/no-go pending pilot). Bugs harvested from implementer-model debugging
trajectories on generated tasks: a generator model produces task + test
suite + reference solution; an implementer works a scripted
code–test–debug loop with a commit per iteration; the last failing state
before green is a bug with an exact, by-construction answer key. No contamination
from existing bug corpora (task types may still be familiar), unbounded N (this is where the scale for H2 comes from, if
the pilot passes, plus corpus-contamination-free confirmation for H3 — and the
only arm where H1 is testable at all), bugs that are real model mistakes
rather than planted
ones. Population caveat (bugs models make on synthetic tasks, reviewed with
the task statement available) is disclosed and checked via cross-arm
agreement.

*Status (2026-06-15):* the first pilot is a NO-GO for its exact recipe,
not for the factory arm generally. It tested short generated tasks plus a
from-scratch implementer loop, and 23 of 24 trajectories one-shot to green
(even the weak tier), yielding 1 trajectory bug. See
`factory/pilot/SUMMARY.md`. The live question is whether a revised factory
can produce model-authored, reviewable bugs: likely next mini-pilots are
**reference-reject harvesting** (repair generator references that fail their
own suites, with task/test consistency and blinded detectability screening)
and/or a harder-task trajectory recipe. With H1 (author-reviewer
independence) now the lead hypothesis, this is no longer optional: the
factory is the *sole* current data path for H1, so a viable factory variant
— or some other source of model-authored bugs — is required, not merely nice
to have.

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

- **Author-reviewer pairing** (H1, factory arm only): the bug's author
  model is recorded, and every reviewer is crossed against
  same-lineage-as-author vs. different-lineage-as-author. Requires
  model-authored bugs with known authorship, so this condition does not
  exist on the mined arm (human author).
- **Ensemble structure** (H2): cross-lineage panel of k models (distinct
  family trees) vs. k independent samples of the best single model, at
  matched call count. k = 3 initially. [Note 2026-07-26: panel size is an
  open, pilot-informed decision — this section says k = 3, the open-questions
  list says 3 vs 5, and the committed power simulation ran k = 4, so the
  committed power evidence analyzes neither stated choice. The power
  analysis will be redone at the chosen k before registration.] "Diversity" in practice converged
  on *lineage* diversity; the claim is about family trees, not checkpoints.
  "Best model" is pre-registered from external benchmarks before any
  collection — never selected on this experiment's own data
  (winner's-curse guard). Sampling parameters, seeds where supported, and
  provider routing metadata are pinned/recorded so the self-ensemble is
  genuinely compute-matched.
- **Lineage gradation** (H2, candidate cell): an in-family panel (k
  distinct models from one family, e.g. three Claude variants) sits
  between self-ensemble and cross-lineage panel. Scott's speculation: a
  smaller-but-nonzero bonus, with "very small" deserving considerable
  prior weight. Include if pilot cost allows; estimation framing.
- **Prompt variant** (H3): point-only ("list file:line of anything that
  looks wrong; no explanations") vs. standard explanatory review. H3 is a
  paired two-prompt comparison on the models being tested; "weak" is model
  selection, not a design factor.
- **Model tier**: weak tier (e.g. kimi, glm, grok-fast class) vs. strong
  tier (frontier Claude / GPT / Gemini). Tier is a roster fact, not an H3
  design dimension: H2 uses the strong tier; H3's core runs on the weaker
  models, comparing the two prompts on those models. The mechanism behind
  H3 (do explanatory reviews flag a location then reason themselves out of
  it?) is probed directly in the explanatory outputs, not via a capability
  interaction. Exact roster pinned at harness-build time.

H2 runs with the explanatory prompt at the strong tier. For H3, every model
that is tested runs **both** prompts — don't segregate prompt by model,
which would both alias the prompt effect with model identity and forfeit
the within-model pairing that cancels model skill on top of bug difficulty.
Shared cells run once and serve all analyses.

**Collection as atoms; panels composed in analysis.** Reviews are
non-agentic and independent, so a k-model panel's output is just the union
of k individual (model, bug) reviews — there is no separate "panel" to
collect. Collect R independent samples of every (model, bug, prompt) cell
with R ≥ the largest ensemble size k of interest; then every self-ensemble
(k samples of one model) and every panel (k distinct models, one sample
each) is composed post hoc by union at matched call count. R > 1 is
required regardless: the compute-matched baseline *is* k independent
samples of the best model, and within-model sample spread is the quantity
that distinguishes "diversity helps" from "more samples help." Pilot
caveat: self-ensemble independence requires real sampling diversity
(temperature > 0, no response caching, no deterministic provider routing);
if a model's R samples are near-identical the self-ensemble is spuriously
weak and the diversity bonus is inflated — measure within-model sample
diversity before trusting any H2 number. Composability holds *because*
reviews are independent; adding a live synthesis/debate step would break it
and force panels to be run rather than composed.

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
- **Goodness: a primary endpoint, not a fused score (revised 2026-06-14).**
  The single primary endpoint for all three hypotheses is **real bugs
  detected** (recall against the answer key) — scalar, no free parameter,
  and what every H is actually about. **FDR = FP/(FP+TP) is reported as a
  companion, never folded into a ranking.** There is deliberately no scalar
  goodness fusing them and no lexical order: a scalar would need a
  false-positive cost ratio C, and C is *not ours to set* — the cost of a
  false positive depends on the reader's workflow and tolerance, so we
  report recall and FDR and let each reader apply their own exchange rate.
  (This supersedes the v1.2 lexical/guardrail metric, which composition-
  averaging made vacuous — exact ties vanish on rationals — and which still
  smuggled in an implicit ordering.)
- **Novel pointers** (locations outside any answer-key span) are not
  auto-scored as false positives — the answer key only knows the curated
  bug. FDR is estimated from a **sample** of out-of-key pointers per
  condition (with a CI), not a full census: it is a reported companion, not
  a tested endpoint, so a sampled estimate suffices and the human
  adjudication cost stays low. Confirmed-real novel findings are reported
  separately.
- **FDR is load-bearing for H3 (and H2) as confound control.** The obvious
  null for "point-only finds more bugs" is "point-only makes the model flag
  more," raising recall by sheer volume; for panels, pooling more reviewers
  inflates pointers. Recall alone cannot separate better perception from
  greater promiscuity — recall shown against a non-ballooning FDR can. So
  every recall claim is reported with its paired FDR, even though FDR is
  not itself ranked.

## Analysis

Pre-registered claim structure (from the power simulation,
`analysis/power_sim.py` — run before any collection):

- **Confirmatory: H3 main effect at the weak tier** (point-only vs.
  explanatory recall). Well-powered at the planned corpus size (≈0.87 at
  N=50 for a +15pp-or-larger effect; only ~0.56 at +10pp, so the
  confirmatory threshold is declared at +15pp).
- **Estimation framing: H2 (panel).** Union-level paired tests are
  underpowered at any feasible mined-arm N unless the roster is strongly
  specialized (the diversity model normalizes capability away and sweeps
  profile dispersion; e.g. ≈0.31 power at N=50 / ≈0.67 at N=150 for an
  induced +15pp panel advantage, rising to ≈0.87 at N=150 only at a +20pp
  gap). Reported as estimates with bootstrapped CIs — union-recall curves,
  overlap matrices — upgradeable to confirmatory only if pilot-estimated
  parameters say the power exists (factory-arm scale and/or per-sample
  analysis).
- **H1 (author-reviewer) — estimation, factory-arm only, not yet
  power-analyzed.** Estimand is the cross-lineage-minus-same-lineage recall
  gap on model-authored bugs (paired per bug). It was not in the original
  power sim (which covered the panel and prompt effects), and it has no data
  path until the factory arm exists, so for now it is estimation-framed
  with power TBD once that arm and its N are settled.
- **Primary uncertainty estimates** come from a mixed-effects logistic
  model (or bootstrap clustered by bug and repo) over per-sample
  outcomes — this uses all k×N observations rather than N collapsed
  unions. Per-bug McNemar-style tests are reported as a simple robustness
  check, not the primary analysis.
- H1 descriptives: same-lineage vs. cross-lineage recall (and paired FDR)
  per author family — does a model under-find its own family's bugs?
- H2 descriptives: union-recall curves (recall vs. number of reviews
  pooled) for diverse panel vs. self-ensemble, with paired FDR; overlap
  matrix showing which models contribute unique catches.
- H3 descriptives: per-bug paired recall with its paired FDR, point-only
  vs. explanatory, over the tested (weaker) models; cross-arm agreement
  check between mined and factory corpora. Mechanism probe: in the
  explanatory outputs, how often a real bug's location is flagged then
  reasoned away — and whether point-only recovers those.
- Contamination sensitivity: recency analysis over commit dates, repo
  popularity, and model release dates; factory-arm bugs are the
  contamination-free comparison set.

### Pre-registration: estimands, permutation test, and composition multiplicity

Panels are composed post hoc from collected atoms (see Conditions), so the
space of formable panels is combinatorial — and reporting the best-looking
composition would be fishing (a max over a large, correlated comparison set
is biased upward and almost surely "finds" a diversity bonus by chance).
The defense is to pre-register estimands and tests *before* collection (the
design blog post, published first, is the timestamped pre-registration
vehicle) and to define the science-question estimand as an **expectation
over compositions, never a maximum**:

- **H2 confirmatory estimand.** The composition-averaged union-recall gap
  at matched k: mean over k-model panels minus mean over k-sample
  self-ensembles, at each k, averaging over both model composition and
  sample draw (Monte-Carlo the C(M,k) space when enumeration is
  impractical). One pre-declared object per k; nothing to select, so no
  fishing surface.
- **H2 test.** A permutation/randomization test of "heterogeneity beyond
  sample count": under the null the source-model label on a pooled set of k
  reviews is uninformative (a k-panel is exchangeable with k pooled
  samples), so relabel and recompute the gap to build the reference
  distribution. The composition multiplicity is absorbed into that null
  distribution rather than corrected after the fact — the principled,
  fishing-immune test of the H2 claim.
- **Engineering panels, separate from the science.** Reporting specific
  deployable rosters (the full pool; the specific cross-lineage k-panel one
  would actually run) is legitimate *only if those compositions are named
  in advance* — a small pre-declared set, Holm-corrected or reported with
  honest CIs. A pre-named panel answering the engineering question is fine;
  a hand-picked panel answering the scientific question is not.
- **Confirmatory / exploratory wall.** Anything discovered by slicing
  compositions post hoc (by family, tier, bug type) is exploratory,
  labeled as such, walled off from the pre-registered claims, and feeds the
  next round of hypotheses — not this round's conclusions. Looking is
  permitted; reporting a discovered maximum as a pre-specified test is not.
- **Forking paths already closed.** The "best model" in the self-ensemble
  baseline is pre-registered from external benchmarks, not chosen on this
  corpus; the sample-draw degree of freedom is handled by averaging over
  draws in the estimand.
- **Recall and FDR average independently — no fused metric to average.**
  Since goodness is a single endpoint (recall) plus a reported companion
  (FDR), composition-averaging is unproblematic: average the recall gap
  over compositions (the confirmatory estimand carrying the permutation
  test) and average FDR over compositions (reported alongside), each with
  its own CI. There is no ordering or scalar to average, which is exactly
  why dropping the fused metric (v1.2 → v1.3) also dissolved the
  averaging-kills-the-tiebreaker problem.

## Relationship to model-collaboration-study

Same parent question ("when does heterogeneous multi-model collaboration
beat the best single model at matched compute?"), much narrower probe: code
review domain, real-bug corpus, weeks not months, publishable as a blog
post. Deliberately does *not* reuse the study's executor/IR — standaloneness
is the point. The compute-matched-baseline discipline is inherited from the
study's design; findings here feed back as input to it.

## Repo shape (target layout — several entries are planned, not yet present)

```
corpus/    bug tuples + fetch script + curation notes
prompts/   review and extraction prompts, plain text
run.py     collection; --smoke runs ~3 bugs × 2 models for pennies
score.py   programmatic scoring against answer-key spans (+ sampled FDR)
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
   and the factory-pilot post precede collection —
   drafts kept private until published.)

Each phase gets a spec in `specs/` before implementation, per dev-workflow.

## Open questions

- Final model roster and exact pinned IDs (decide at phase 2; "best
  model" for the H2 self-ensemble baseline pre-registered from external
  benchmarks).
- k for the panel (3 vs 5) — decide after pilot cost data.
- ~~Blog venue~~ — resolved 2026-06-10:
  https://writingcommitmentdevice.substack.com/.
- Agentic-review arm: models browsing the repo (what Scott actually relies
  on operationally) tested as its own arm against the same corpus,
  separate from the non-agentic core. More moving parts; future scope,
  worth mentioning in the writeup.
- ~~Novel-pointer adjudication policy~~ — resolved 2026-06-12/14: recall
  is the sole primary endpoint, FDR a reported companion estimated from a
  *sample* of out-of-key pointers (not a full census), which keeps the
  collection-phase human cost low. See Scoring.
- ~~Author-reviewer independence framing~~ — resolved 2026-06-14: promoted
  to **H1** (the lead hypothesis), per the post's order. Open sub-question:
  its only data path is the factory arm, so H1 lives or dies with the
  factory pivot (see Corpus status note).
- Contamination tightening before analysis (re-review partial on finding
  #9): record roster models' stated training cutoffs at roster-pinning
  time and pre-define the exclusion rule for possibly-known commits in
  the sensitivity analysis.
- Factory arm go/no-go — pending the feature_002 pilot.
- Write a repeatable, overtly Bayesian formulation of the power analysis
  (equivalent results, better fit to Scott's thinking) for reuse on
  future experiments. Not blocking; verified frequentist version stands
  (Scott worked through it 2026-06-11).
