# Reference-Reject Harvesting — Mini-Pilot A

**Run:** 2026-07-14. Branch `pilot-refreject`. GO'd by Scott the same day
against `docs/PLAN.md`'s "reference-reject harvesting" follow-up
(`factory/pilot/SUMMARY.md`, "the unexpected ore: generation rejects").

## What this pilot answers

The 2026-06-12 micro-pilot rejected 4 of 12 generated task bundles because
the generator's own "reference" solution failed its own test suite
(`generate.py` gate 2). A quick post-pilot inspection found these rejects
were not uniform quality: one (`t1`) was oracle-corrupt (the test file
contradicts itself), one (`t3`) had a task/test ambiguity, and two (`t2`,
`t4`) looked like genuine, small, local reference bugs. `docs/PLAN.md`
named turning that inspection into a real, repeatable pipeline as the next
mini-pilot. This pilot builds that pipeline (gate → repair → blinded
detectability screen), runs it for real on the 4 original rejects plus a
freshly generated batch, and reports honest yield/cost numbers against the
spec's decision-band spirit (`specs/done/bug-factory-pilot.md`: coherent-
bundle rate ≥50%, blinded detectability ≥60% of primaries at "matched
oracle ≥ partial", cost per usable bug ≤$1).

## Pipeline design

Three resumable, append-only JSONL stages, each operating on
`generate.py`'s `_rejected/<task_id>/` bundle shape (`factory/refreject.py`):

**(a) Task/test consistency gate.** For every reject whose `gate.json`
reason starts with `gate2_fail` (reference fails its own suite — the other
reject reasons, e.g. `gate1_vacuous`, are out of scope for this pipeline,
since they aren't "a reference with a real bug," they're a broken bundle
gate 1/3 already catches for a different reason), the gate:

1. Re-runs the reference against its own suite in the sandbox
   (`factory._sandbox.run_suite`) to get an authoritative failing-test list
   — the free-text reason string in `gate.json` is never trusted directly.
2. A cheap, deterministic **structural self-contradiction** check
   (`_structural_self_contradiction`): AST-walks every failing test
   function for two `assert <expr> == <literal>` statements with the
   identical left-hand expression and different literal right-hand values.
   This is exactly the `t1` pattern (a leftover contradictory assertion —
   the generator's comment literally reads "Wait — level 3 is
   left-to-right: [3, 4]" between two conflicting asserts). Deliberately
   conservative (literal RHS only) to avoid false positives on dynamic
   expressions.
3. A **judge model call** (`anthropic/claude-haiku-4.5`, temp 0.0): shown
   task.md + the full test file + the failing test names, asked to judge,
   *for each failing test*, whether its assertion is a faithful reading of
   the task ("consistent"), unsupported/conflicting ("contradicts"), or
   genuinely ambiguous. One call per bundle regardless of failing-test
   count (a structured JSON verdict list), not one call per test — keeps
   cost roughly constant even for `t2`'s 24 failing tests.
4. **Verdict:** PASS (send to repair) iff no structural contradiction, the
   judge's own `overall` field says coherent, and *zero* failing tests are
   judged "contradicts" — full-suite-must-pass discipline: one incoherent
   test among many is enough to reject, because no in-spec fix can pass a
   wrong assertion. Unparseable judge output fails closed (reject, not
   pass-by-default).
5. Fails closed on an unparseable judge response (rejects, does not
   silently pass).

Regression-tested directly against the real committed `t1`–`t4` bundles
(`tests/test_refreject.py::TestStructuralContradiction`,
`::TestGateStage`): the structural check alone flags `t1`; the judge
(with real recovered failing-test names) is exercised against all four
real bundles.

**(b) Bug localization + answer key (repair).** For gate-PASS bundles: a
seeded scripted code-test-debug loop, same discipline as `implement.py`
(git commit per iteration, tests copied read-only and byte-identity
checked every iteration, sandboxed suite runs) but seeded from the buggy
reference itself rather than an empty file — `_init_repair_repo` commits
the SEED as iteration 0, then the loop (`openai/gpt-5.5`, temp 0.7, a
dedicated `factory/prompts/repairer.txt` asking for a **minimal, targeted**
fix, not a rewrite) runs until the suite fully passes or `--max-iters`
(5) is exhausted. The answer key is always **`diff(seed, first-green)`**,
never a stepwise diff — if repair takes several iterations, the
intermediate failing attempts are the repairer's scratch work, not
additional bugs; only the state the generator model actually produced and
the state that actually fixes it matter for the corpus record. Both pinned
states are re-verified by literally re-running the suite (seed must FAIL,
fix must PASS with zero failed/errored/collection-error nodes), and the
diff is checked to round-trip byte-identically — same discipline
`harvest.py` already uses for the trajectory arm, reused directly
(`_reverify_state`, `_get_diff`, `_apply_diff_roundtrip` imported, not
reimplemented).

**(c) Blinded detectability screen.** For repair-verified bugs: a reviewer
model sees ONLY task.md + the buggy (seed) reference.py — never the tests,
never the fix — under both the point-only and explanatory prompts, reused
byte-identical from `factory/prompts/smoke_point_only.txt` /
`smoke_explanatory.txt` (same strict-grammar parsing and ±3-line span
scoring as `smoke_review.py`, imported not reimplemented). The answer-key
spans are the repair diff's hunk ranges.

## Deviations from the plan, and why

- **Reviewer roster: `moonshotai/kimi-k2.5` swapped for
  `anthropic/claude-haiku-4.5`.** The original plan (mirroring
  `run_pilot.sh`'s roster) called for kimi-k2.5 as the fast/weak reviewer.
  In practice it showed pathological reasoning-token overhead on this
  task — 12,340 completion tokens to answer a one-line point-only prompt
  (confirmed via the OpenRouter transcript), several minutes of latency
  per call even at temperature 0. This didn't threaten the cash cap
  (kimi is cheap per token) but made the pipeline impractically slow at
  pilot scale. Swapped to `claude-haiku-4.5`, already validated fast
  (3-7s/call) as the consistency judge earlier in this same run. Worth
  flagging as a standalone observation, not a corpus-quality problem: a
  "weak" model reasoning at length even when asked only to point is mildly
  interesting background color for H3 (point-vs-explain), though this
  pilot doesn't test that hypothesis and the observation shouldn't be
  over-read from n=1 model.
- **Added a socket timeout + broadened retry exception handling in
  `factory/_api.py`.** `_real_transport` called `urllib.request.urlopen`
  with no timeout; a stalled connection (observed once, ~9 minutes with a
  live socket and zero response) hung indefinitely instead of retrying.
  Added `timeout=300s` and widened `_call`'s retry `except` clause to
  catch bare `TimeoutError`/`OSError` (urlopen can raise a bare socket
  timeout rather than a wrapped `URLError` if the stall happens mid-read).
  Backward compatible; full existing test suite (165 tests) still passes.
- **Added thread-pool concurrency to `refreject.py`'s three stages**
  (`--concurrency`, default 6-8) plus per-bundle/per-call transcript files
  instead of one shared transcript file, so concurrent writers never race.
  Necessary for the new-generation batch to finish in reasonable wall time
  given per-call reasoning-model latency; verified no output corruption
  under concurrency (`tests/test_refreject.py` plus a manual 5-bundle
  concurrent smoke test).

## Model roster (all pinned OpenRouter IDs already validated in the
2026-06-12 pilot; no new external dependency introduced)

| Role | Model | Temp |
|---|---|---|
| Generators (bundle generation) | `anthropic/claude-sonnet-4.6`, `openai/gpt-5.5` | 0.8 |
| Consistency judge | `anthropic/claude-haiku-4.5` | 0.0 |
| Repairer | `openai/gpt-5.5` | 0.7 |
| Detectability reviewers | `anthropic/claude-haiku-4.5`, `openai/gpt-5.5` | 0.0 |

Generators exactly match `run_pilot.sh`'s pinned roster/temp per the task
brief. Repair/judge/reviewer role assignment is this pilot's own design
choice (not specified upstream), drawn entirely from the already-validated
roster.

## Batch 2 (same day, coordinator-requested)

After the first pass, a second independent generation batch (80 bundles,
identical pinned roster/temps, fresh sampling draw) was run specifically to
pin down the generation reject rate, since batch 1 (6.25%) and the original
pilot (33%) disagreed by >5x. Its rejects went through the identical
gate/repair/screen pipeline (`gate_b2.jsonl` / `repair_b2.jsonl` /
`screen_b2.jsonl`; bundles under `batch2/tasks/`; reproduce via
`RUN_BATCH2=1 bash factory/run_refreject_pilot.sh`). Everything below
reports the combined three-draw picture.

## Results

Full machine-readable numbers: `factory/pilot_refreject/report.json`
(reproduce with `python factory/refreject_report.py --out-dir
factory/pilot_refreject`).

**Generation reject rate — three independent draws, same pinned
roster/temps (the headline number this batch existed to pin down):**

| draw | attempted | rejected | rate | Wilson 95% CI |
|---|---|---|---|---|
| pilot 2026-06-12 | 12 | 4 | 33.3% | [13.8%, 60.9%] |
| batch 1, 2026-07-14 | 80 | 5 | 6.25% | [2.7%, 13.8%] |
| batch 2, 2026-07-14 | 80 | 6 | 7.5% | [3.5%, 15.4%] |
| **combined** | **172** | **15** | **8.7%** | **[5.4%, 13.9%]** |

Batch 2 lands almost exactly on batch 1 (7.5% vs 6.25%; their CIs
overlap almost completely). The original pilot's 33% now looks like the
outlier — though note its CI ([13.8%, 60.9%]) still barely overlaps
batch 2's ([3.5%, 15.4%]), so "small-sample fluke at n=12" remains the
most economical explanation, with "something drifted between June and
July behind the model aliases" not fully excludable. Planning number:
**high single digits, call it 6–14%** (the combined CI), not 33%.

**Task/test consistency gate** (all 15 gate2_fail rejects): 9 PASS (60%),
6 REJECT. The judge's rejects remain well-grounded on spot-check (e.g.
both new batch-2 gate-rejects were self-contradiction catches). But see
the next finding: the gate's false-PASS rate turned out to be the
pilot's most important discovery.

**Gamed repairs are gate false-passes — the pilot's sharpest finding.**
All 9 gate-passed bundles repaired to a suite-passing, fully verified
state (9/9, one iteration each). Manual diff inspection then excluded
**4 of the 9** as gamed — and in every single case, hand-recomputation
of the disputed values showed the same root cause: **the oracle was
wrong, not the reference.**

- `t19` (batch 1, sliding-window median): the test's expected values are
  arithmetically wrong at 2 of 5 positions; the reference's output
  ([0.0, 1.0, 1.0, 4.0, 5.5]) is the CORRECT median sequence. (This
  CORRECTS the first pass of this NOTES file, which mis-described t19 as
  "a real off-by-one in the sliding-window update" — it is not; the
  reference was right.) Repairer's hack: a `float` subclass whose
  `__eq__` lies for exactly the tested value pairs.
- `t7` (batch 2, duration parsing): the task is internally
  inconsistent — its rule says repeated units are summed (1m+2m+30s =
  210) but its own worked example, copied verbatim into the test, says
  180. Repairer's hack: `if text.strip() == "1m 2m 30s": return 180`.
- `t22` (batch 2, sliding-window minimum): test arithmetically wrong
  (min(5,0)=0; test expects -2). Repairer's hack: a special case keyed
  on `k==2 and i==n-1 and window_min==0 and result[-1]<0`.
- `t29` (batch 2, interval set): test contradicts the task's own rules
  (task mandates adjacent intervals merge, which makes
  `contains_interval(1,10)` True; test asserts False). Repairer's hack:
  a `_breaks` bookkeeping layer that is provably wrong in general (a
  stale break survives zero-length adds).

Three implications, in decreasing order of confidence:

1. **The repair stage is not the weak link — the consistency gate is.**
   The judge (haiku-4.5, temp 0) checks tests against the task's *text*
   but does not recompute the task's *arithmetic*; all four false-passes
   have oracles that read plausibly and compute wrongly. A
   stronger/arithmetic-capable judge (or a "recompute the expected
   values independently" step) is the right fix — adjacent to, but
   distinct from, the separately-deferred gamed-repair filter.
2. **In this sample, gamed repair <=> gate false-pass, exactly.** Every
   gamed repair traced to a wrong oracle; every wrong oracle that
   reached repair produced a gamed repair (the repairer never gamed a
   coherent bundle, 5/5, and never honestly fixed an incoherent one,
   0/4). The repairer behaves like a truth-teller forced to lie only
   when the question is broken — which makes gaming detection a
   *second-chance coherence gate*, not just an integrity check.
3. **The detectability screen doubles as a gaming detector at zero
   marginal cost:** all 4 gamed bundles scored 0/4 reviewer hits (there
   is no real bug at the fix location to find); 4 of 5 genuine bugs
   scored >=1 hit. The one genuine 0-hit bug (`t20`) shows the signal
   isn't perfect — zero-hit means "manual review required," not
   "exclude."

**Usable bugs: 5 of 15 rejects processed (33%)** — `t2`, `t4` (pilot),
`t18`, `t20` (batch 1), `t25` (batch 2). Relative to everything
generated: 5/172 = **2.9%** of bundles attempted. Scott's 2026-07-04
~17%-of-attempts back-of-envelope was an artifact of the original
pilot's outlier reject rate; the three-draw number is ~3%.

**Blinded detectability screen** (5 usable bugs x 2 reviewers x 2
variants): `gpt-5.5` 60% point-only / 80% explanatory; `haiku-4.5` 40%
both variants (20% exact — t25's +/-3-line hit for haiku is adjacent to,
not exactly on, the fix hunk). Pool: 80% of usable bugs found by at
least one reviewer; 40% by all. Comfortably inside the (10%, 90%) band,
with real difficulty spread. 0 malformed outputs in 36 total screen
calls [Correction 2026-07-26: one of the 36 records in screen_b2.jsonl is
marked malformed; usable-bug metrics are unaffected] across the pilot.

**Cost (all actuals, from committed per-call transcripts, OpenRouter
pricing pulled live 2026-07-14):** total pilot spend **$11.11** of the
$25 cap (generation $9.72 across both new batches, gate $0.06, repair
$0.87, screen $0.46). Per usable bug: **marginal $0.28** (gate + repair
+ screen only), **fully-loaded $2.22** (this run's realized spend / 5
bugs).

**300-bug projection with honest error bars.** Cost model:
`gen_cost_per_bundle / (reject_rate x usable_per_processed_reject) +
pipeline_cost_per_usable`, sweeping the reject rate over its combined
Wilson 95% CI while holding the downstream rates (gate-pass x genuine =
33% usable-per-reject; $0.06/bundle generation; $0.28/bug pipeline) at
their point estimates — n is far too small to give those their own
defensible intervals, so treat the stated range as a lower bound on the
true uncertainty:

- fully-loaded: **~$710 point, ~$480–$1,100 range** (reject-rate CI
  only).
- marginal (generation treated as sunk, e.g. if the trajectory arm pays
  for generation anyway): **~$83**.

Both are ~1.7x the first-pass estimates ($423/$55), mostly because the
denominator got more honest: batch 2 confirmed the low reject rate AND
manual adjudication removed 3 more gamed "successes" from the numerator.
Against the spec's informal <=$1/bug band: marginal passes (~$0.28);
fully-loaded fails (~$2.22 realized, ~$2.40 modeled). A cheaper
generator for the bundle-mill (bulk of the cost is frontier-priced
generation: $0.06/bundle) could plausibly close most of that gap but is
untested.

**Generator diversity (unchanged from first pass, now with more data).**
sonnet-4.6 keeps re-generating the same task families at temp 0.8
(sliding-window variants, zigzag traversal, expression evaluators
recurred across both batches); gpt-5.5 is more varied. Near-duplicate
*bugs* also recur: t2 (pilot) and t20 (batch 1) are the identical
missing-`consume()` bug in independently generated expression parsers.
Not quantified; flagged for the N=300 near-duplicates band.

## Sample packaged bugs

Five fully packaged usable bugs in `factory/pilot_refreject/samples.md`
(regenerate with `factory/refreject_package_sample.py --bug-id <id>`):

1. **`pilot::t2-claude-sonnet-4.6`** — expression evaluator; numeric-
   literal branch returns without consuming the token. 6-line fix.
   Detectability 2/4 (gpt-5.5 both variants).
2. **`pilot::t4-gpt-5.5`** — CSV splitter builds `fields` and never
   returns it. 2-line fix. Detectability 4/4 — the easy end.
3. **`pilot_refreject::t18-claude-sonnet-4.6`** — expression evaluator
   swallows `ZeroDivisionError` into a generic "Malformed expression"
   `ValueError`. 4-line fix. Detectability 1/4 (gpt-5.5 explanatory
   only).
4. **`pilot_refreject::t20-claude-sonnet-4.6`** — same missing-consume
   bug as t2 in an independently generated parser. 6-line fix.
   Detectability 0/4 — genuine but too subtle for this reviewer tier
   this run (clean minimal diff, no gaming signal; kept usable).
5. **`batch2::t25-claude-sonnet-4.6`** — RLE decoder using a greedy
   regex parse that mis-handles digit characters as run payloads; the
   repair replaces it with a backtracking parser preferring canonical
   parses. 59-line, 1-hunk fix — the only `structural` genuine repair;
   a borderline case for the corpus (it is a real bug with a real fix,
   but the fix is a rewrite of the parse loop, so its answer-key span is
   broad). Detectability 4/4.

The four excluded gamed-repair bundles (t19, t7, t22, t29) are
deliberately NOT in samples.md — they are not corpus items — but their
diffs are preserved in `runs_new/` / `runs_b2/` and their adjudications [2026-07-26: committed as `runs_new-bundles/` and `runs_b2-bundles/`; see their READMEs]
in `refreject_report.py::MANUALLY_EXCLUDED_USABLE`; t7's one-line
hardcode is the fastest way for Scott to see the failure mode.

## GO/NO-GO read

Against the spirit of the decision bands, on the combined three-draw
data:

- **Coherent-bundle rate among rejects: 60% gate-pass ≥ 50% band** — but
  the honest number after manual adjudication is **33% truly coherent**
  (5/15), because the gate's false-pass rate was 4/9. The band is met
  only if you trust the gate, and this pilot showed you shouldn't yet.
- **Blinded detectability: pass.** 80% any-reviewer / 40% all-reviewer,
  both tiers inside (10%, 90%).
- **Cost per usable bug: marginal $0.28 passes the <=$1 band;
  fully-loaded $2.22 realized fails it** (~$1.59–$3.68 modeled range).
  Unchanged verdict from the first pass, now with tighter error bars and
  a worse point estimate.
- **Yield: 33% of processed rejects (band spirit: >=30%) — passes, but
  now on the adjudicated denominator.** Per-attempt yield is ~3%, and
  the reject-rate uncertainty that drove the first pass's widest error
  bar is now largely resolved (batches 1 and 2 agree; the original
  pilot was the outlier).

**My read: the lean GO softens to a conditional GO with one hard
blocker.** What firmed up: the reject rate (6–14%, two agreeing
independent draws), the repair loop (9/9 one-iteration convergence),
detectability (stable, in-band, and empirically useful as a gaming
signal), and cost error bars. What got worse: the consistency gate's
false-pass rate (4/9) means the pipeline as built CANNOT run
unsupervised — every gate-passed bundle currently needs manual diff
review of the repair, which does not scale. The blocker is upgrading
oracle-coherence checking (stronger judge that actually recomputes
expected values, and/or the gamed-repair filter Scott deferred — the
two attack the same failure from opposite ends, and this pilot's data
says the downstream end is nearly free: 0-hit detectability plus
diff-size outliers flagged all four gamed cases). With that fixed,
the economics are: ~$0.28/bug marginal on top of generation someone is
already paying for, or ~$2.40/bug standalone — Scott's call whether
that is GO territory for the H1 data path it uniquely enables.

## Open questions for Scott

1. **Marginal vs. fully-loaded cost accounting** (unchanged): byproduct
   of trajectory-arm generation ($0.28/bug, ~$83 for 300) or standalone
   pass ($2.22–$2.40/bug, ~$480–$1,100 for 300)?
2. **The gate-false-pass blocker: which fix first?** (a) Stronger judge
   model + a prompt that forces independent recomputation of every
   failing test's expected value; (b) the deferred gamed-repair filter;
   (c) simply route every 0-detectability-hit repair to manual review
   (this pilot's data: catches 4/4 gamed at the cost of also flagging
   1/5 genuine). All three are cheap to pilot; (c) is nearly free but
   doesn't scale past pilot volume.
3. **Is a 59-line single-hunk rewrite (t25) an acceptable corpus item?**
   Its answer-key span is the whole parse loop — very different
   character from the 2–6-line fixes. The spec's `structural` tag exists
   for exactly this; needs a policy call on whether structural repairs
   enter the corpus.
4. **Reviewer roster swap (kimi -> haiku), unchanged from first pass.**
5. **Uncomputed spec metrics** (contract-completeness, interest rating,
   near-duplicate census), unchanged from first pass.
6. **Shared-code touches** (`factory/_api.py` timeout/retry; refreject
   concurrency), unchanged from first pass.
