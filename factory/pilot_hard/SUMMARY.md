# Mini-Pilot B (Hard-Task Trajectory Recipe) — Results and Go/No-Go

**Run:** 2026-07-14, branch `pilot-hardtasks`. Roster identical to the
2026-06-12 pilot (`factory/run_pilot.sh`): generators
`anthropic/claude-sonnet-4.6` + `openai/gpt-5.5` (temp 0.8, n=6 each);
implementers `openai/gpt-5.5` (frontier), `anthropic/claude-haiku-4.5`
(mid), `moonshotai/kimi-k2.5` (weak), temp 0.7, `--max-iters 6`. Recipe
changes and prompt-dev history in `NOTES.md`.

## Headline: harder tasks did not move the needle. 36/36 one-shot.

Two arms were run over the same six hard tasks (stateful classes with >= 3
interacting behaviors, 120-200-line references, 16-18-test suites — task
shapes verified by hand) [Correction 2026-07-26, against the committed
tasks: references span 72-181 lines and suites collect 14-18 tests; the
original ranges overstated the smaller tasks]:

**Arm 1 — seeded (the pilot recipe): implementer starts from the
generator's partial/buggy `seed.py` with its failing pytest output.**

| Implementer tier | runs | one-shot success | multi-commit (>=2, success) | non-success | multi-commit yield |
|---|---|---|---|---|---|
| frontier (gpt-5.5) | 6 | 6 | 0 | 0 | 0% |
| mid (haiku-4.5) | 6 | 6 | 0 | 0 | 0% |
| weak (kimi-k2.5) | 6 | 6 | 0 | 0 | 0% |
| **total** | **18** | **18** | **0** | **0** | **0%** |

**Arm 2 — ablation: same six hard tasks, from scratch (no seed), original
implementer prompt.** Run because arm 1's washout confounded two changes
(task difficulty, seeded start); this isolates them.

| Implementer tier | runs | one-shot success | multi-commit (>=2, success) | non-success | multi-commit yield |
|---|---|---|---|---|---|
| frontier (gpt-5.5) | 6 | 6 | 0 | 0 | 0% |
| mid (haiku-4.5) | 6 | 6 | 0 | 0 | 0% |
| weak (kimi-k2.5) | 6 | 6 | 0 | 0 | 0% |
| **total** | **18** | **18** | **0** | **0** | **0%** |

**Harvest: 0 primaries, 0 probes, from 36 trajectories.** Against the
>= 30% multi-commit band: 0% on every tier, both arms. This is a stronger
negative than the 2026-06-12 pilot (23/24 one-shot), on tasks that are
3-5x larger and verifiably interaction-heavy.

## Diagnosis: the visible test suite is the leak, not task ease per se

The seeded arm failed for a legible reason: giving the implementer the
seed *plus its failing pytest output* converts development into targeted
repair. Even the weak tier patched 1-6 named failing tests in one pass
(e.g. kimi-k2.5 one-shot the h1-claude-sonnet seed with a
single-character `<` → `<=` boundary fix). The from-scratch ablation then
removed the repair shortcut and *still* one-shot everywhere — because the
full test file, with exact expected values for every behavior, is in the
prompt. A 16-18-test suite is a complete, unambiguous executable
specification of a <= 250-line module; writing code to a complete spec of
that size is transcription for the 2026 model generation, weak tier
included.

Real multi-commit debugging arises from what these trajectories lack:
specification ambiguity, hidden behavior, state too large to hold in one
context, and consequences that surface at a distance. The scripted loop
as currently shaped (single file, full oracle visible) removes all of
them by construction. Task "difficulty" in the algorithmic sense was
raised — and it did not matter, because difficulty was never the binding
constraint; *information completeness* was.

## Sample bugs: none harvested; what exists instead

The nearest artifacts to corpus bugs are the generator-planted seed
defects, which ARE plausible, local, reviewable:

1. **h1-claude-sonnet-4.6** (rate limiter): sliding-window purge uses
   `dq[0] < cutoff` where the window contract requires `<=` — boundary
   off-by-one; 6 failing tests.
2. **h2-gpt-5.5** (TimedLRUCache): `put` on an existing key updates value
   and timestamp in place without refreshing recency order (reference
   deletes and reinserts); 2 failing interaction tests about
   eviction-after-overwrite.
3. **h4-gpt-5.5** (dependency-aware workflow queue): `reschedule`
   reassigns a fresh insertion-order counter, breaking the
   original-insertion tie-breaker; 1 failing test.

These look exactly like the corpus bugs the experiment wants — but they
are **planted by the generator on request**, not organic implementer
mistakes, so they carry generator authorship and the ecological caveat of
designed defects. That is the planted/reference-reject family
(mini-pilot A's territory), not trajectory harvesting. If used, they must
be labeled `origin: seed-planted` with `generator_model` as author.

## Cost

Total mini-pilot B spend: **$3.93** (OpenRouter, token-metered from
committed transcripts): generation $2.32 (12 v4 bundles, 8 coherent) +
seeded arm $0.55 + ablation arm $0.64 + prompt-dev $0.42. Soft cap $25;
~$21 unspent.

## Other observations

- **Generation coherence 8/12 (67%)** — sonnet-4.6 2/6 (its four rejects
  all `gate4_seed_complete`: told not to announce the gap, it produced
  seeds that pass everything), gpt-5.5 6/6.
- **Seed self-labeling**: before the leak gate, 2/2 accepted sonnet seeds
  announced their own defect in the docstring ("tie-breaking is
  INCOMPLETE ..."). `gate4_seed_leak` now rejects lexically-marked seeds;
  the pilot batch's seeds were verified clean by hand.
- **Task-domain clustering**: 6/8 coherent tasks are scheduler / retry /
  rate-limiter / cache variants. If any future variant GOes, the
  generator prompt needs explicit domain rotation or the corpus will be
  near-duplicates.
- Implementer wall-times: haiku one-shot each ~150-line class in seconds;
  36 runs took ~30 minutes wall-clock in three parallel tier lanes.

## Recommendation: NO-GO for this recipe; one specific variant left worth piloting

NO-GO for "harder tasks + partial seeds" as a trajectory-bug source. The
ablation says harder still-fully-specified tasks will not produce
multi-commit trajectories at any tested tier; scaling task size further
within the single-file, full-suite-visible shape attacks the wrong
variable.

The untested variant this pilot's data specifically points at is
**deliberately constrained implementer context** (already on the
2026-06-12 SUMMARY's list): hide the test file. The implementer sees
task.md only; the loop returns failing test *names* only (or bare
pass/fail counts) per iteration. That restores specification
incompleteness — the property real tasks have and these trajectories lack
— and pytest names alone do not pinpoint expected values. Cheap to test:
one prompt template change plus dropping `{test_file}`; harvest again
unchanged. Prediction worth registering before running it: the weak tier
goes multi-commit first; frontier may still one-shot if task.md stays
this exhaustive. (A second sub-variant — terser task.md with edge cases
kept only in tests — would break the no-hidden-oracle rule; the
contract-completeness screen would have to adjudicate what reviewers can
fairly be expected to catch.)

If constrained context also fails, trajectory harvesting on generated
single-file tasks is dead for the current model generation, and the
factory arm should consolidate on the planted/reference-reject family
(mini-pilot A) with its authorship caveats, or move to multi-file task
shapes as a separate, more expensive pilot.

## Follow-up (2026-07-14, same day): constrained implementer context — also fails the band

The recommended variant was run immediately (coordinator GO): the
implementer never sees the test file, and per-iteration feedback is
failing test **names only** (`implement.py --feedback names`, prompts
`implementer_blind.txt` / `implementer_blind_seed.txt`). Same six tasks,
same tiers, two sub-arms (from-scratch and seeded), 36 more trajectories.

**Arm 3 — blind, from scratch:**

| Implementer tier | runs | one-shot success | multi-commit (>=2, success) | non-success | multi-commit yield |
|---|---|---|---|---|---|
| frontier (gpt-5.5) | 6 | 5 | 1 | 0 | 17% |
| mid (haiku-4.5) | 6 | 6 | 0 | 0 | 0% |
| weak (kimi-k2.5) | 6 | 6 | 0 | 0 | 0% |
| **total** | **18** | **17** | **1** | **0** | **6%** |

**Arm 4 — blind, seeded:** 18/18 one-shot, all tiers 0%.

**Pilot total across all four arms: 71/72 one-shot; 1 bug harvested.**
Best cell (blind-scratch frontier, 17%) is still well under the 30% band.

**Registered prediction: FALSIFIED.** SUMMARY predicted the weak tier
would go multi-commit first under constrained context. The opposite
happened: kimi-k2.5 one-shot all 12 blind runs; the single multi-commit
trajectory came from the FRONTIER tier (gpt-5.5 on h4-gpt-5.5,
blind/scratch). With an exhaustive task.md, all tiers can transcribe the
spec; the residual failure was one subtle algorithmic slip, which tier
does not obviously protect against at n=1.

**The one harvested bug is exactly what the corpus wants** — which makes
the yield problem sharper, not softer. gpt-5.5, implementing the
dependency-aware workflow queue blind, wrote a `_would_create_cycle` DFS
that misses the back-edge to the candidate task when it appears via a
transitive dependency; one interaction test failed
(`test_cycle_rejection_leaves_queue_usable`); the self-authored fix is 8
diff lines / 2 hunks adding the back-edge check. Plausible, local,
reviewable, organic. Artifacts committed under
`factory/pilot_hard/harvested/` (run dirs are gitignored). At this rate
the trajectory factory costs ~$1.55 in implementer spend per bug
(acceptable) but ~36 trajectories per bug (the pipeline-throughput
problem), with no demonstrated way to raise the rate.

**Why even blindness fails:** the no-hidden-oracle rule forces task.md to
state every edge case the tests exercise, so hiding the tests hides only
the exact assertion values — the spec remains complete. Specification
incompleteness cannot be restored without breaking the reviewer contract
this corpus is built on. That tension is structural, not a tuning issue.

## Final read (supersedes the section above where they differ)

**NO-GO on trajectory harvesting for single-file generated tasks, this
model generation — now tested across task difficulty, seeding, and
context constraint.** 72 trajectories, four recipe variants, three tiers:
1 harvestable bug. The 2026-06-12 easy-task result was not about easy
tasks; the scripted single-file loop with a contract-complete spec is
one-shottable by every 2026 tier tested, and the corpus's own
no-hidden-oracle rule blocks the one lever (spec incompleteness) that
would change that. Remaining factory options are the ones outside this
recipe family: the planted/reference-reject arm (mini-pilot A), or
multi-file/multi-module tasks where context genuinely cannot hold the
whole system (a different, more expensive pilot design).

## Cost (final)

Total mini-pilot B spend: **$4.94** of the $25 cap — generation $2.32,
seeded arm $0.55, from-scratch ablation $0.64, blind-scratch $0.55,
blind-seeded $0.45, prompt-dev $0.42. Token-metered from committed
transcripts; no provider balance failures.

## Provenance

Tasks: `factory/pilot_hard/tasks/` (8 coherent bundles + 4 rejects with
`gate.json`). Runs (gitignored nested repos, digests in
`trajectories.jsonl`): `runs/` (seeded, 18), `runs_noseed/` (ablation,
18), `runs_blind_scratch/` (18), `runs_blind_seeded/` (18). Harvests:
`harvest.jsonl` (empty), `harvest_noseed.jsonl` (empty),
`harvest_blind_scratch.jsonl` (1 primary), `harvest_blind_seeded.jsonl`
(empty); the harvested bug's buggy/fixed/diff artifacts are committed
under `harvested/`. Prompt-dev history:
`prompt_dev/` + `NOTES.md`. Drivers: `factory/run_pilot_hard.sh`,
`factory/run_trajectories_hard.sh`, `factory/run_trajectories_noseed.sh`.
Metrics: `metrics.py` (both arms). All 94 pre-existing factory tests pass
with the extended `implement.py` (`--seed`/`--prompt` strictly additive).
