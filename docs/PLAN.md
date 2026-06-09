# Review Diversity — Plan

v1.0 — 2026-06-09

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
writeup as motivating anecdote only.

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

Real bugs from public OSS repos: mine small, single-concern fix commits;
the parent commit is the buggy state, the fix diff is the answer key. Corpus
is a committed list of `(repo_url, fix_sha, file_paths)` tuples plus a fetch
script — fully reconstructible from public data.

Target: 30–50 bugs after filtering. The filter is the long pole and is
manual: each candidate must be **detectable by reading the code** (not only
observable via tests or runtime behavior), small enough to inline (single
file or a small set), and genuinely a bug (not a refactor labeled "fix").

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

- **Ensemble structure** (H1): diverse panel of k models vs. k independent
  samples of the best single model, at matched call count. k = 3 initially.
- **Prompt variant** (H2): point-only ("list file:line of anything that
  looks wrong; no explanations") vs. standard explanatory review.
- **Model tier** (H2): weak tier (e.g. kimi, glm, grok-fast class) vs.
  strong tier (frontier Claude / GPT / Gemini). Exact roster pinned at
  harness-build time.

H1 runs with the explanatory prompt at the strong tier. H2 is the 2×2 of
prompt variant × tier. Shared cells run once and serve both analyses.

## Scoring

- **Point-only output** scores programmatically: a pointed location is a hit
  if it lands inside (or within a few lines of) a fix-diff hunk. No judge.
- **Explanatory output** gets one extraction call per review to pull claimed
  locations into the same format, then the same script. The extraction
  prompt is pinned in the repo like everything else.
- **Novel pointers** (locations outside any fix hunk) are not auto-scored as
  false positives — the answer key only knows about the fixed bug. They go
  to a spot-judge queue; confirmed-real novel findings are reported
  separately. Track false pointers per review as the precision metric.

## Analysis

- H1: union-recall curves (recall vs. number of reviews pooled) for diverse
  panel vs. self-ensemble; per-bug paired comparison at matched k; overlap
  matrix showing which models contribute unique catches.
- H2: per-bug paired recall and precision, point-only vs. explanatory,
  within each tier; the interaction (does the point-only delta shrink at the
  strong tier?) is the headline test.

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

1. **Corpus.** Mining script + manual curation pass. Exit: 30–50 vetted
   bugs committed. (Expected long pole — budget accordingly.)
2. **Harness.** run.py / score.py with --smoke mode. Exit: smoke run green
   end-to-end on 3 bugs × 2 models.
3. **Pilot.** ~10 bugs, full condition grid. Exit: saturation check passed,
   cost-per-cell known, scoring spot-checked by hand.
4. **Collection.** Full corpus × full grid. Results committed.
5. **Analysis + writeup.** analyze.py figures; blog post draft; repo made
   public and linked.

Each phase gets a spec in `specs/` before implementation, per dev-workflow.

## Open questions

- Final model roster and exact pinned IDs (decide at phase 2).
- k for the panel (3 vs 5) — decide after pilot cost data.
- Blog venue and whether the post itself goes through simple-publications.
- Whether to add a planted-bug arm if mined-commit curation yields too few
  detectable bugs.
