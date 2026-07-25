# Mini-Pilot C (Algorithmic-Depth Trajectory Recipe) — Prediction and Results

**Run:** 2026-07-14, branch `pilot-algdepth`. Tests Scott's challenge to
mini-pilot B's conclusion: pilot B scaled task SIZE and found 71/72
one-shot, concluding spec incompleteness is unavailable inside the
no-hidden-oracle contract. The challenge: size was the wrong axis — a
spec can be complete about WHAT while the HOW stays hard. Pilot B's own
single harvested bug was an organic algorithmic slip (DFS back-edge miss)
from the FRONTIER model. Hypothesis under test: ALGORITHMIC DEPTH, not
size, produces multi-commit debugging under complete specs.

Recipe details and domain table in `NOTES.md`. Generator:
`openai/gpt-5.5` (temp 0.6), one call per assigned domain, 9-domain
rotation. Implementer roster identical to pilots A/B: `openai/gpt-5.5`
(frontier), `anthropic/claude-haiku-4.5` (mid), `moonshotai/kimi-k2.5`
(weak), temp 0.7, `--max-iters 6`, from-scratch, FULL pytest output
(the most implementer-favorable arm — difficulty must come from the
algorithm, not from context constraint).

## Generation results (before trajectories)

10 generation calls (9 domains + 1 retry), 8 coherent, 2 rejects — both
gate2 (reference fails its own suite), both hand-written-expected-value
errors of exactly the kind pilot A catalogued:

- `a3-weighted-interval-dp` (reject): the "all mutually overlapping"
  test's intervals were not in fact all mutually overlapping under the
  stated touching-is-compatible rule; reference correctly returned 9
  against a hand-written expected 7.
- `a8-welford-variance` (first attempt, reject): a large/small-magnitude
  correctness test asserted a value the (correct) reference's Welford
  accumulation legitimately disagreed with; regenerated cleanly on retry.

All 8 accepted seeds were re-verified by hand post-gate: each passes
EVERY correctness test and fails EXACTLY the one performance/precision
test — the naive-complexity canary confirms every enforceable constraint
genuinely discriminates (a naive-but-correct transcription of the spec
FAILS these suites).

Trajectory task selection (6 of 8, maximizing category rotation; graph
gets the extra slot as the most edge-case-rich family and because
a6-bridges deliberately replicates the shape of pilot B's one harvested
bug): `a1-palindrome` (string), `a4-merge-intervals` (interval),
`a5-scc-tarjan` (graph), `a6-bridges` (graph), `a8-welford-variance`
(numeric), `a9-nqueens-pruned` (backtracking). Held out: `a2-kmp-search`,
`a7-union-find-cycles` (coherent, unused — available for a follow-up arm).

## REGISTERED PREDICTION (committed before any trajectory was run)

Pilot B falsified weak-tier-first under context constraint — but that was
because its binding axis (spec completeness) did not separate tiers: all
tiers can transcribe. Algorithm construction under a complexity
constraint SHOULD separate tiers — that is roughly what capability tiers
measure. Classic algorithms are also heavily represented in frontier
training data, which protects the frontier tier most.

I predict:

1. **Multi-commit yield rises materially over pilot B in at least two
   tiers** (pilot B's from-scratch full-output arm: 0% everywhere).
2. **The >= 30% band is reached by at least one tier, and that tier is
   the WEAK tier** (kimi-k2.5): >= 2/6 multi-commit. Reasoning: subtle
   invariants (Manacher with leftmost tie-break, multi-edge bridge
   semantics, exact-0.0 Welford, iterative-not-recursive Tarjan) are
   where first-pass slips concentrate, and full pytest feedback makes
   recovery-within-6-iters likely, so slips become multi-commit
   SUCCESSES (harvestable) rather than exhausted runs.
3. **Ordering: weak >= mid > frontier.** Mid (haiku-4.5) >= 1/6;
   frontier (gpt-5.5) <= 1/6 (0-17%) — frontier one-shots textbook
   algorithms most reliably.
4. **Total yield >= 3/18 (~17%)**, versus pilot B's 1/72 (1.4%).
5. **Secondary, on bug class**: at least one harvested bug will be a
   pure PERFORMANCE bug (all correctness tests green at the buggy SHA,
   only the perf test red) — a class pilot B could not produce at all,
   and arguably the most ecologically realistic class for the corpus.
   Caveat registered up front: perf-bug fix diffs may be whole-algorithm
   rewrites (large, less local than pilot B's 8-line back-edge fix);
   harvest-quality assessment must report locality honestly.

Score-against-band, per tier, after data lands: see Results below.

## Results: 18/18 one-shot. The transcription ceiling holds for algorithmic depth.

| Implementer tier | runs | one-shot success | multi-commit (>=2, success) | non-success | multi-commit yield |
|---|---|---|---|---|---|
| frontier (gpt-5.5) | 6 | 6 | 0 | 0 | 0% |
| mid (haiku-4.5) | 6 | 6 | 0 | 0 | 0% |
| weak (kimi-k2.5) | 6 | 6 | 0 | 0 | 0% |
| **total** | **18** | **18** | **0** | **0** | **0%** |

**Harvest: 0 primaries, 0 probes.** Against the >= 30% band: 0% on every
tier. This is the strongest negative in the series — stronger than pilot
B's 71/72 — because the tasks were verified a priori to be
non-transcribable-naively: every seed (a genuinely correct naive
implementation) FAILS these suites, so passing required producing the
stated-complexity algorithm, and all three tiers did, first try, on all
six domains.

These were not lucky passes or test-gaming. Hand inspection of the
committed-state solutions: all three tiers produced genuine Manacher's
(mirror/radius arrays) for a1 including the leftmost tie-break; iterative
explicit-stack SCC for a5; bridge-finding with edge-id (not parent-node)
tracking for a6 — the exact multi-edge invariant this task planted, and
the same shape as pilot B's one harvested frontier bug — one-shot even
from the weak tier; textbook Welford (delta/delta2/M2) for a8; pruned
backtracking with column/diagonal sets for a9. The single retry event in
18 runs was a formatting retry (haiku emitted unparseable output once on
a6; its re-emission passed everything), not an algorithmic failure.

## REGISTERED PREDICTION: SCORED — FALSIFIED on every substantive point

1. "Multi-commit yield rises materially in at least two tiers" — **WRONG**
   (0% in all three tiers, exactly pilot B's from-scratch number).
2. ">= 30% band reached by at least one tier, and it will be the weak
   tier" — **WRONG** (no tier above 0%; kimi-k2.5 one-shot Manacher's
   algorithm, iterative Tarjan, and the multi-edge bridge invariant).
3. "Ordering weak >= mid > frontier; frontier <= 1/6" — the frontier
   sub-claim is trivially true (0/6) but for the wrong reason: the
   predicted tier separation **does not exist**. Algorithm construction
   under a complexity constraint did NOT separate the 2026 tiers on these
   classic problems.
4. "Total yield >= 3/18" — **WRONG** (0/18).
5. "At least one harvested bug will be a pure performance bug" — **WRONG**
   (nothing was harvested; no run ever entered a failing state).

The reasoning error is instructive and symmetrical to pilot B's falsified
weak-tier-first prediction: I assumed subtle-invariant algorithms are
where first-pass slips concentrate. For CLASSIC, named, heavily-published
algorithms, the opposite holds — these are among the best-represented
artifacts in every tier's training data. The no-hidden-oracle contract
forces task.md to name the complexity bound, and naming the bound
effectively names the algorithm ("O(n) longest palindromic substring" IS
Manacher's; "O(V+E) bridges" IS Tarjan low-link). Complete spec +
canonical algorithm = retrieval, not construction — the task collapses
back to transcription with a longer lookup step. Pilot B's organic
frontier bug came from a NON-classic, bespoke composition (cycle checking
inside an ad-hoc workflow queue with app-specific semantics), which is
exactly the region this pilot's design — classic subtle-invariant
territory, per its own brief — selected away from.

## Harvested-bug quality

Nothing to assess: zero harvested bugs. What exists instead, as in pilot
B: eight committed naive seeds (`tasks/*/seed.py`) that are plausible,
local, reviewable performance/precision bugs (correct code, wrong
complexity: O(n^2) expand-around-center, sum-of-squares variance with
catastrophic cancellation, edge-removal-BFS bridges, ...) with
by-construction failing tests — but they are generator-authored designed
defects (`origin: seed-planted` family, pilot A's territory and caveats),
not organic trajectory bugs. Note they ARE a new bug CLASS relative to
pilot A/B's planted defects: performance bugs whose every correctness
test passes. If the corpus ever wants that class, this pilot's generator
produces it cheaply and reliably (8/10 coherence) — but via the planted
path, with its authorship caveats, not via trajectories.

## Cost

Total mini-pilot C spend: **$1.97** (provider-measured: OpenRouter usage
24.744 -> 26.709; token-metered cross-check $1.96): generation $1.62 (10
calls: 9 domains + 1 retry, 8 coherent), trajectories $0.34 (frontier
$0.22, weak $0.08, mid $0.04), plus ~$0.01 in an API call orphaned by a
host-session crash mid-run (the weak lane's first attempt; rerun cleanly).
Soft cap $10; ~$8 unspent. No provider balance failures. One
infrastructure note: the host session crashed mid-pilot (after
frontier/mid lanes completed, during kimi's first call); state was
resumed from disk, the orphaned run dir deleted, and the weak lane rerun
synchronously — kimi per-run wall times 21-366 s.

## Verdict on the algorithmic-depth diagnosis

**NO — algorithmic depth does not revive trajectory harvesting inside the
no-hidden-oracle contract.** Scott's challenge was reasonable ex ante (a
complete WHAT-spec genuinely leaves HOW open; the seeds prove naive
transcription fails these suites) — but the axis it names is already
saturated for this model generation *in the region compatible with the
contract*: classic algorithmic depth is retrievable, and the contract's
requirement to state the complexity bound turns the spec into a pointer
at the canonical solution. With pilots A/B/C together: task size (B),
seeding (B), context constraint (B), and now algorithmic depth (C) have
all failed to break the one-shot ceiling on single-file generated tasks.
"Just make harder problems" is exhausted within single-file: the
remaining untested regions are (a) bespoke/non-canonical algorithmic
composition — where pilot B's single organic bug actually lived — which
is hard to generate ON DEMAND precisely because non-canonical means
non-retrievable for the generator too, and it cannot be made hard-to-solve
while staying fairly-specified and reviewer-checkable; and (b) multi-file
/ multi-module tasks where context, not knowledge, binds (a different,
more expensive pilot). The factory arm's live options remain the
planted/reference-reject family (pilot A), optionally extended with this
pilot's performance-bug class, plus the mined arm.
