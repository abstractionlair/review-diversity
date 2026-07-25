# Mini-Pilot C — Algorithmic-Depth Trajectory Recipe

**Run:** 2026-07-14, branch `pilot-algdepth`. Follows mini-pilot B's
final read (`factory/pilot_hard/SUMMARY.md`): 72 trajectories across four
recipe variants (seeded/scratch x full-output/blind), 71 one-shot, 1
harvested bug. Pilot B scaled task SIZE (stateful multi-behavior modules,
>=3 interacting behaviors) and concluded the no-hidden-oracle contract
structurally blocks spec incompleteness, the only lever that reliably
produces multi-commit debugging.

**Scott's challenge (what this pilot tests):** pilot B scaled the wrong
axis. A spec can be complete about WHAT a function must do while HOW to
do it efficiently/correctly stays genuinely hard. The evidence was already
in pilot B's own data: its one harvested bug was an organic algorithmic
slip (a DFS back-edge miss on a duplicated dependency edge) from the
FRONTIER-tier model, not a weak-tier transcription failure. Hypothesis:
ALGORITHMIC DEPTH, not size, produces multi-commit debugging under
complete specs.

## Recipe

1. **Domain-rotated generation** (`factory/generate_algdepth.py`,
   `factory/prompts/generator_algdepth.txt`): single function or small
   class (not a stateful multi-behavior module — the opposite axis from
   pilot B), classic subtle-invariant algorithm territory: string
   algorithms with complexity requirements, interval/graph algorithms
   with tie-breaking and edge-case-rich semantics, numerically careful
   accumulation, backtracking with pruning. Domain is ASSIGNED per
   generation call from a fixed 9-domain rotation (`_DOMAINS` in
   `generate_algdepth.py`), not left to the model's discretion — pilot
   B's clustering lesson (6/8 coherent "hard" tasks were
   scheduler/retry/cache variants when domain choice was free at temp
   0.8) is a rotation-guarantee problem, not a prompting problem, so this
   pilot fixes it structurally instead of hoping for diversity.

2. **Enforceable performance/precision constraints.** Every task carries
   a test that a naive-but-plausible transcription of the spec measurably
   fails: either a wall-clock performance test (adversarial input size
   tuned so the stated-complexity algorithm finishes in well under a
   second while a naive higher-complexity approach fails an explicit
   threshold within a few seconds — never by hanging the suite) or a
   numerical-precision test (a naive formula suffers real, traceable
   error, e.g. catastrophic cancellation in variance calculation).
   Complexity/threshold requirements are stated explicitly in task.md —
   the no-hidden-oracle rule applies to performance requirements exactly
   as it does to behavioral edge cases.

3. **Gates reused unchanged**: gates 1-3 (`factory.generate._run_gate` —
   stub-fails, reference-passes-twice/flaky-check) against reference.py,
   run byte-identically to pilots A/B. `factory/generate_hard.py` (copied
   into this worktree via `git show pilot-hardtasks:factory/generate_hard.py`
   — it lives only on the pilot-hardtasks branch, not main) supplies gate
   4 (seed partiality) and the seed self-labeling leak gate, reused
   unmodified.

4. **seed.py repurposed**: in pilot B, the seed's one gap was "one
   interacting behavior wrong/incomplete." Here the gap is specialized to
   "correct but naive-complexity" — a genuinely correct implementation of
   the domain's textbook NAIVE algorithm (true O(n^2) brute force, true
   sum-of-squares variance, etc.), passing every correctness test and
   failing only the performance/precision test, with the same
   no-self-labeling requirement (no "slow"/"naive"/"O(n^2)"/"TODO" etc. in
   comments). This doubles as a naive-complexity canary: if the generated
   seed doesn't fail the performance test, gate 4 rejects the bundle,
   which independently confirms the performance test actually
   discriminates complexity (not just theater).

5. **Trajectories: from-scratch only, FULL pytest output feedback**
   (`factory/prompts/implementer.txt`, unmodified — same prompt pilot B's
   noseed ablation used). No seed fed to the implementer, no blinding of
   the test file. This is the cleanest test of the hypothesis: if
   algorithmic depth alone (not context constraint, not module size)
   produces multi-commit debugging, it should show up here, with every
   other variable held at its most implementer-favorable setting. Same
   pinned roster as pilots A/B: `openai/gpt-5.5` (frontier),
   `anthropic/claude-haiku-4.5` (mid), `moonshotai/kimi-k2.5` (weak),
   temp 0.7, `--max-iters 6` (pilot B's final choice).

## Performance-test engineering (why this needed real care)

The sandbox (`factory/_sandbox.py`) has a hard per-suite timeout (default
60s, SIGKILL on expiry) and `harvest.py` re-verification treats a
timed-out suite as integrity-failed, not as a legitimate failing test —
so a badly-tuned adversarial input doesn't corrupt data, but it does waste
a generation call (gate rejects on `_timeout`) or, worse, silently
produces an unharvestable multi-commit run. The generator prompt requires
every performance test to assert an explicit `time.perf_counter()`
threshold (never rely on the suite-level timeout to signal a failure) and
size the adversarial input conservatively: the naive path should fail
within roughly 2-8 seconds, never risk tens of seconds. Domains were
individually hand-checked for two failure modes before writing the
prompt: (a) Python's C-implemented string/sort builtins can mask an
intended-naive complexity (`str.find`, `list.sort` are fast enough that a
"naive" seed built on them might still pass) — the prompt explicitly
requires the naive seed to hand-roll the naive algorithm, not lean on a
fast builtin; (b) recursive DFS-shaped algorithms (SCC, bridges) can blow
Python's default recursion limit on the adversarial-size graph — domains
a5/a6 require an iterative (explicit-stack) implementation.

## Domain rotation (9 domains, target 8-10 coherent, run trajectories on 5-6)

| slug | category | algorithm | naive seed |
|---|---|---|---|
| a1-palindrome | string | Manacher-class O(n) longest palindromic substring | O(n^2) expand-around-center |
| a2-kmp-search | string | KMP O(n+m) pattern occurrences | hand-rolled O(nm) nested loop |
| a3-weighted-interval-dp | interval | O(n log n) DP + bisect weighted scheduling | O(n^2) linear-scan DP |
| a4-merge-intervals | interval | O(n log n) sort + merge (touch = overlap) | O(n^2)-O(n^3) repeated rescan |
| a5-scc-tarjan | graph | O(V+E) iterative Tarjan SCC | O(V(V+E)) all-pairs reachability |
| a6-bridges | graph | O(V+E) iterative Tarjan bridges (multi-edge case) | O(E(V+E)) edge-removal-BFS |
| a7-union-find-cycles | graph | O(alpha(n)) union-find cycle avoidance | O(V+E) BFS-per-call reachability |
| a8-welford-variance | numeric | Welford online variance (precision, not timing) | sum-of-squares (catastrophic cancellation) |
| a9-nqueens-pruned | backtracking | pruned backtracking N-Queens count | full-permutation generate-and-validate |

Domain diversity intentionally spans the brief's suggested families:
string (a1, a2), interval (a3, a4), graph (a5, a6, a7), numeric (a8),
backtracking (a9) — a6 in particular echoes pilot B's own harvested bug
(duplicate-edge / back-edge handling) as a direct, deliberate replication
target rather than a coincidence.

## Registered prediction

See `SUMMARY.md` — registered before any trajectory was run.

## Results

See `SUMMARY.md`: 18/18 one-shot (all tiers, all six domains), 0
harvested bugs, registered prediction falsified on every substantive
point. Verdict: classic algorithmic depth is retrieval, not construction,
for the 2026 tiers — the no-hidden-oracle contract's stated complexity
bound names the canonical algorithm, collapsing the task back to
transcription-with-lookup. Run provenance: runs/ (18 nested repos,
gitignored), committed digest `trajectories.jsonl`, lane logs
`lane_{frontier,mid,weak}.log`, empty `harvest.jsonl` (harvest.py ran
byte-identical to main over all 18 runs: 0 qualifying).

Operational note: the host session crashed mid-pilot after the frontier
and mid lanes completed, orphaning the weak lane's first API call. State
was resumed from disk; the orphaned run dir (no meta.jsonl, empty
solution.py) was deleted and the weak lane rerun synchronously,
task-by-task, in the foreground. meta.jsonl-less run dirs are invisible
to metrics.py/harvest.py/build_digest.py, so a crash of this shape cannot
silently contaminate the yield table.
