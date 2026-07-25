"""Generate and coherence-gate ALGORITHMIC-DEPTH task bundles (mini-pilot C).

Variant over factory/generate.py: requires FOUR files like generate_hard.py
(adds seed.py) but steers difficulty along a different axis. Pilot B scaled
task SIZE (stateful multi-behavior modules) and found 71/72 one-shot: a
complete spec is transcribable regardless of module size. This pilot tests
Scott's counter-hypothesis — a spec can be complete about WHAT while HOW
stays hard — by generating small, single-function/single-class tasks whose
difficulty is purely ALGORITHMIC: classic subtle-invariant problems (string
algorithms with complexity requirements, interval/graph algorithms with
edge-case-rich semantics, numerically careful accumulation, backtracking
with pruning), each carrying an enforceable performance or numerical-
precision constraint that a naive-but-plausible transcription fails.

One generation call per DOMAIN (see _DOMAINS below) — domain is assigned,
not left to the model's discretion, to guarantee rotation (pilot B's
clustering lesson: 6/8 coherent tasks were scheduler/retry/cache variants
when domain choice was left free at temp 0.8).

Reuses factory.generate's gate-1..3 logic (stub/reference/flaky checks
against reference.py) unchanged, and factory.generate_hard's seed
machinery: gate 4 (seed.py must run cleanly and be genuinely partial) and
the seed self-labeling leak gate. seed.py here specializes to "correct but
naive-complexity" rather than "one interacting behavior wrong" — the
naive/efficient split IS the partial-credit gap this pilot cares about.

Usage
-----
    python factory/generate_algdepth.py --model <openrouter-model-id> \\
                                        --out factory/pilot_algdepth/tasks \\
                                        [--temp 0.8] [--domains a1,a3,a7]

Exit codes
----------
    0  success (including partial — rejected bundles are data)
    1  API error after retries
    2  missing OPENROUTER_API_KEY; namespace isolation unavailable without
       --allow-unisolated (fail closed)
"""

import argparse
import datetime
import json
import os
import re
import sys
from pathlib import Path

_HERE = Path(__file__).parent
_ROOT = _HERE.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from factory import _sandbox
from factory._api import APIError, _call
from factory._sandbox import run_suite
import factory.generate as _gen  # reuse _run_gate, _make_stub, gate machinery
import factory.generate_hard as _genhard  # reuse seed-leak markers + seed gate


# ── Domain rotation ─────────────────────────────────────────────────────────
# One assignment per generation call. slug is used in the task_id so domain
# is legible from the bundle name without opening meta.json. category is
# recorded in meta.json for the domain-diversity check at task-selection time.

_DOMAINS: dict[str, dict] = {
    "a1-palindrome": {
        "category": "string",
        "brief": """\
DOMAIN: Longest palindromic substring.

Function: `longest_palindromic_substring(s: str) -> str`. Return the
longest contiguous palindromic substring of `s`. Required complexity:
O(n) or O(n log n) (Manacher's algorithm is the standard O(n) approach;
an O(n log n) approach, e.g. binary search + hashing, is also acceptable).

Tie-break rule (state explicitly in task.md): if multiple substrings tie
for the maximum length, return the one with the SMALLEST starting index
(leftmost).

Edge cases to test: empty string -> "" ; single character; all-identical
characters (e.g. "aaaaaaaa", the whole string is the answer — this is
also the classic worst case for a naive expand-around-center approach);
a string with no palindrome longer than length 1 (e.g. "abcdefg", any
correct single-character answer at the leftmost tie is acceptable per the
tie-break rule); an even-length palindrome as the unique answer (e.g.
"abba" embedded in noise); an odd-length palindrome as the unique answer.

Naive approach (for seed.py): expand-around-center or brute-force
substring-check WITHOUT the Manacher optimization — O(n^2) worst case,
which is naturally triggered by long constant-character runs.

Performance test recipe: build `s = "a" * 15000` (worst case for naive
expand-around-center). Assert `longest_palindromic_substring(s) == s` AND
wall time < 1.5 seconds. The O(n) reference should finish in well under
0.1s; the O(n^2) naive seed should take several seconds on this input but
terminate (no risk of hanging — bound the naive cost by keeping the
adversarial string at 15000, not larger).""",
    },
    "a2-kmp-search": {
        "category": "string",
        "brief": """\
DOMAIN: Find all occurrences of a pattern in text (KMP-style).

Function: `find_all_occurrences(text: str, pattern: str) -> list[int]`.
Return a list of all starting indices (0-based) where `pattern` occurs in
`text`, including OVERLAPPING occurrences, in ascending order. Required
complexity: O(n + m) where n = len(text), m = len(pattern) (e.g. the
Knuth-Morris-Pratt failure-function algorithm).

Edge cases to test: empty pattern (define and state the behavior
explicitly, e.g. raise ValueError — pick one and be exact); pattern
longer than text -> []; overlapping matches (e.g. text="aaaa",
pattern="aa" -> [0, 1, 2]); pattern equals text exactly -> [0]; pattern
not present -> [].

Naive approach (for seed.py): a HAND-WRITTEN nested loop that, for each
candidate start position in text, compares characters of pattern one at a
time (a textbook O(n*m) brute-force scan). Do NOT use Python's built-in
`str.find`/`in`/`re` for the naive version — those are C-implemented and
fast enough to mask the complexity gap; the naive seed must be a genuine
character-by-character Python loop.

Performance test recipe: build an adversarial case that is worst-case for
naive nested-loop search: `text = "a" * 20000 + "b"`,
`pattern = "a" * 10000 + "b"`. Assert the result is `[10000]` AND wall
time < 1.5 seconds. KMP finds this instantly; the naive nested loop does
~10000 comparisons at each of ~10000 near-match start positions
(~1e8 character comparisons), which should take a few seconds in a pure
Python loop but terminate well within the suite budget.""",
    },
    "a3-weighted-interval-dp": {
        "category": "interval",
        "brief": """\
DOMAIN: Weighted interval scheduling (maximum total value, non-overlapping).

Function: `max_value_schedule(intervals: list[tuple[int, int, int]]) -> int`.
Each interval is `(start, end, value)` with `start < end`. Select a subset
of intervals such that no two selected intervals overlap, maximizing the
sum of `value`. Return the maximum total value (an int). Overlap rule
(state explicitly): two intervals with `a.end == b.start` do NOT overlap
(touching is allowed; a later interval may start exactly when an earlier
one ends). Required complexity: O(n log n) — sort by end time, then DP
with binary search (`bisect`) to find the latest compatible interval per
step, rather than a linear scan per step (which is O(n^2)).

Edge cases to test: empty list -> 0; single interval -> its value;
all intervals mutually overlapping (only the best single one is
selectable); intervals that exactly touch (both are selectable, since
touching is not overlapping — the sharp edge case); duplicate intervals;
negative values mixed with positive (skipping a negative-value interval
can be optimal); intervals not given in sorted order (must sort
internally).

Naive approach (for seed.py): correct O(n log n)-shaped DP over intervals
sorted by end time, but finding the "latest compatible interval" via a
LINEAR backward scan instead of `bisect` — O(n^2) overall. This is
functionally correct, just slow at scale.

Performance test recipe: build `n = 6000` intervals,
`intervals = [(i, i + 1, (i % 7) - 3) for i in range(6000)]` (adjacent
touching intervals, mixed positive/negative values, deterministic).
Assert the returned value matches the correct total AND wall time < 1.5
seconds. The O(n log n) reference finishes in well under 0.2s; the O(n^2)
naive linear-scan DP does ~1.8e7 comparisons, which should take a few
seconds in pure Python but terminate comfortably.""",
    },
    "a4-merge-intervals": {
        "category": "interval",
        "brief": """\
DOMAIN: Merge overlapping (and touching) intervals.

Function: `merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]`.
Input intervals may be given in ANY order and may contain duplicates or
single-point intervals (`start == end`). Merge rule (state explicitly):
two intervals merge if they overlap OR TOUCH — i.e. `a.end >= b.start`
(strict inequality is NOT required; touching at a single point counts as
overlapping for this task). Return the merged intervals sorted ascending
by start, each interval `(start, end)`.

Edge cases to test: empty list -> []; single interval; intervals that
only touch at an endpoint (must merge, e.g. `(1, 5)` and `(5, 9)` ->
`(1, 9)`); fully-nested intervals (e.g. `(1, 10)` contains `(3, 4)`);
duplicate intervals; single-point intervals (`start == end`) both
adjacent to and disjoint from ranges; intervals given out of order.
Required complexity: O(n log n) (sort by start, then one linear
left-to-right merge pass).

Naive approach (for seed.py): a correct but quadratic approach —
repeatedly scan the whole (unsorted or partially-sorted) list and merge
any overlapping/touching pair found, restarting the scan from the top
after every merge, until a full pass produces no merge (an
O(n^2)-to-O(n^3)-shaped "keep re-scanning until stable" approach). This
is a natural, plausible thing to write and is fully correct, just slow.

Performance test recipe: build `n = 8000` intervals in REVERSE order,
`intervals = [(2 * i, 2 * i + 1) for i in range(8000)][::-1]` (all
disjoint, deliberately unsorted — forces real sorting/scanning work, not
a lucky already-sorted fast path). Assert the merged result equals the
same 8000 intervals sorted by start AND wall time < 1.5 seconds. The
O(n log n) reference finishes in well under 0.2s; the repeated-rescan
naive approach should take several seconds on 8000 already-disjoint
elements (no merges to find, but O(n) rescans each O(n) long) yet
terminate well within the suite budget.""",
    },
    "a5-scc-tarjan": {
        "category": "graph",
        "brief": """\
DOMAIN: Strongly connected components (directed graph).

Function: `strongly_connected_components(n: int, edges: list[tuple[int, int]]) -> list[list[int]]`.
Nodes are `0..n-1`; `edges` is a list of directed edges `(u, v)`. Return
the list of strongly connected components. Canonical ordering (state
explicitly, to avoid a hidden oracle in output order): sort the NODES
within each component ascending; sort the COMPONENTS by their smallest
node id ascending. Required complexity: O(V + E) (Tarjan's or Kosaraju's
algorithm). **Implement iteratively (explicit stack), not with recursive
DFS** — the performance test's graph requires recursion depth far beyond
Python's default limit if implemented recursively, which would crash the
reference solution during gating.

Edge cases to test: n=0 -> []; isolated node with no edges (its own
singleton component); self-loop (a node with an edge to itself is still
just a singleton SCC, self-loops don't merge it with anything); a single
big cycle covering all nodes (one SCC); a fully disconnected graph
(n singleton SCCs); duplicate edges; a graph that is a DAG (every node is
its own SCC).

Naive approach (for seed.py): correct all-pairs reachability — for every
node, run a BFS/DFS to find which nodes it can reach, and which nodes can
reach it (e.g. via a second BFS/DFS over the reversed edge list), then
group nodes that are mutually reachable. This is O(V * (V + E)), fully
correct, just slow at scale. (This can be implemented recursively or
iteratively — recursion depth is bounded by V/E per single BFS/DFS
call, which is fine at this input's connectivity shape; only Tarjan's
single-pass low-link recursion is the risky one.)

Performance test recipe: build a single large cycle,
`n = 5000`, `edges = [(i, (i + 1) % 5000) for i in range(5000)]` (one big
SCC of all 5000 nodes). Assert the result is `[list(range(5000))]` AND
wall time < 2.0 seconds. The O(V+E) reference finishes in well under
0.3s; the all-pairs-reachability naive approach does ~5000 BFS/DFS calls
each visiting up to 5000 nodes (~2.5e7 node visits), which should take a
few seconds in pure Python but terminate well within the suite budget.""",
    },
    "a6-bridges": {
        "category": "graph",
        "brief": """\
DOMAIN: Bridges (cut edges) in an undirected graph.

Function: `find_bridges(n: int, edges: list[tuple[int, int]]) -> list[tuple[int, int]]`.
Nodes are `0..n-1`; `edges` is a list of undirected edges (each given
once). A bridge is an edge whose removal increases the number of connected
components. Return bridges as `(min(u, v), max(u, v))` tuples, sorted
ascending. Required complexity: O(V + E) (Tarjan's bridge-finding via DFS
low-link values). **Implement iteratively (explicit stack)** for the same
recursion-depth reason as above.

Edge cases to test (this domain's subtle invariant): a MULTI-EDGE between
the same pair of nodes (the same pair `(u, v)` appearing twice in `edges`)
means NEITHER copy is a bridge, even though a single copy of that edge in
isolation would be — removing one copy still leaves the other connecting
u and v. This is the sharp, easy-to-miss case (structurally identical to
the DFS back-edge miss the earlier pilot's one harvested bug had: a
naive/one-copy-of-`edges` visited-tracking implementation flags a
duplicated edge as a bridge when it should not). Also test: a tree graph
(every edge is a bridge); a single cycle (no bridges); a disconnected
graph (multiple components, bridges computed independently per
component); self-loops (a self-loop `(u, u)` is never a bridge and should
not be returned).

Naive approach (for seed.py): correct edge-removal connectivity check —
for each edge, remove it, run BFS/DFS to check whether its two endpoints
are still connected (if not, it's a bridge), then restore it. This
correctly handles the multi-edge case too (as long as it removes only
ONE occurrence of a duplicated edge, matching the semantics above) and is
fully correct, just O(E * (V + E)) overall.

Performance test recipe: build a "chain of triangles" graph deterministically:
for `k` in `range(1500)`, connect nodes `3k, 3k+1, 3k+2` as a triangle
(3 edges each, no bridges inside), and connect consecutive triangles with
one bridging edge `(3k+2, 3k+3)` for `k` in `range(1499)`. This gives
`n = 4500`, ~6000 edges, exactly 1499 real bridges (the connecting edges).
Assert the returned bridge list matches the 1499 connecting edges AND
wall time < 2.0 seconds. The O(V+E) reference finishes in well under
0.3s; the edge-removal-BFS naive approach does ~6000 BFS calls each over
a ~4500-node/6000-edge graph (~2.7e7 node visits), which should take a
few seconds but terminate well within budget.""",
    },
    "a7-union-find-cycles": {
        "category": "graph",
        "brief": """\
DOMAIN: Dynamic connectivity / cycle avoidance under incremental edge
insertion (undirected).

Class: `DynamicGraph` with `__init__(self, n: int)` (n nodes, 0..n-1, no
edges initially) and `add_edge(self, u: int, v: int) -> bool`: adds the
undirected edge `(u, v)` UNLESS it would create a cycle (i.e. u and v are
already connected), in which case it does NOT add the edge and returns
`False`; otherwise it adds the edge and returns `True`. Also provide
`connected(self, u: int, v: int) -> bool`. Required complexity: each
`add_edge`/`connected` call must be near-constant time in practice —
O(alpha(n)) amortized via union-find with path compression and union by
rank/size (NOT a fresh BFS/DFS per call).

Edge cases to test: a self-loop `add_edge(u, u)` always returns `False`
(never added — a node is trivially "connected to itself"); re-adding an
edge between two nodes already directly connected by a PRIOR add_edge
call returns `False` (idempotent — don't double-count); adding edges that
close a longer cycle through several intermediate nodes returns `False`
for the closing edge; two never-connected components report
`connected() == False` until a chain of add_edge calls joins them;
building a spanning tree over n nodes (n-1 successful add_edge calls, all
returning True, in a graph with no cycles at all).

Naive approach (for seed.py): correct BFS/DFS reachability check inside
`add_edge` — before adding, run a BFS/DFS from u to see if it can reach v
using the edges added so far; if so, return False without adding;
otherwise add the edge and return True. Fully correct, just
O(V + E) per call instead of near-O(1).

Performance test recipe: build `n = 4000` and issue `m = 8000` add_edge
calls forming a deterministic sequence: first connect nodes into 4000
disjoint pairs `(2i, 2i+1)` (all succeed), then attempt `edges` between
`(2i+1, 2i+2)` for consecutive pairs repeated with some closing-cycle
attempts mixed in, e.g. alternate between extending a long chain and
re-attempting an edge that already exists two steps back (deterministic,
no randomness). Assert the final count of `True` results matches the
expected spanning-forest edge count AND wall time < 2.0 seconds. The
union-find reference finishes in well under 0.3s; the BFS-per-call naive
approach does up to 8000 BFS calls over a graph that grows to ~4000
nodes/edges (~1e7-3e7 node visits total), which should take a few seconds
but terminate well within budget.""",
    },
    "a8-welford-variance": {
        "category": "numeric",
        "brief": """\
DOMAIN: Streaming mean/variance without catastrophic cancellation.

Class: `RunningStats` with `__init__(self)`, `update(self, x: float) ->
None`, `count(self) -> int`, `mean(self) -> float`, and
`variance(self) -> float` (SAMPLE variance, i.e. divide by `n - 1`; state
this explicitly). Calling `mean()`/`variance()` with zero observations
raises `ValueError`; `variance()` with exactly one observation raises
`ValueError` (sample variance is undefined for n=1) — state both
explicitly. Required approach: Welford's online algorithm (numerically
stable running mean + M2 accumulator), NOT the naive
`E[X^2] - E[X]^2` / sum-of-squares formula. This is an enforceable
NUMERICAL-PRECISION constraint, not a timing one — no wall-clock
assertion needed for this domain.

Edge cases to test: exactly 2 observations (smallest valid variance
case); all-identical values (variance must be EXACTLY 0.0, not a tiny
negative or tiny positive floating-point artifact — assert
`variance() == 0.0` exactly for this case, since Welford's algorithm
should produce exact 0.0 when every update is identical); negative
numbers mixed with positive; a mixture of very large and very small
magnitudes.

Naive approach (for seed.py): track a running sum and running
sum-of-squares (`sum_x`, `sum_x2`), and compute variance as
`(sum_x2 - sum_x**2 / n) / (n - 1)`. This is algebraically correct in
exact arithmetic and passes on ordinary small inputs, but suffers real
catastrophic cancellation when values share a large common magnitude with
small actual spread.

Precision test recipe: feed `RunningStats` 5000 values of the form
`1e8 + (i % 7) * 1e-3` for `i in range(5000)` (large common offset
`1e8`, genuine variance driven only by the tiny `1e-3`-scale term).
Compute the mathematically-expected variance directly from the known
generating formula (a small finite set of residuals `{0, 1e-3, ..., 6e-3}`
repeating — compute the exact sample variance of that residual sequence
in the test using plain, unambiguous arithmetic on the OFFSETS, i.e.
`(i % 7) * 1e-3`, not on the raw 1e8-shifted values, so the expected value
itself is computed in a numerically safe way). Assert
`math.isclose(rs.variance(), expected, rel_tol=1e-6)`. Welford's algorithm
matches to high precision; the naive sum-of-squares formula loses almost
all significant digits at this magnitude ratio (1e8 offset vs 1e-3 spread
is an 11-order-of-magnitude gap) and will be wrong by orders of magnitude
or even negative — trace this by hand before emitting to confirm the gap
is real and reference.py is unambiguously correct.""",
    },
    "a9-nqueens-pruned": {
        "category": "backtracking",
        "brief": """\
DOMAIN: Counting N-Queens solutions via backtracking with pruning.

Function: `count_n_queens_solutions(n: int) -> int`. Return the number of
distinct ways to place `n` non-attacking queens on an `n x n` board (no
two share a row, column, or diagonal). Required approach: backtracking
that places one queen per row and PRUNES immediately on column/diagonal
conflicts (checked incrementally via running sets, not by re-scanning the
whole partial board) — NOT generate-all-permutations-then-validate.

Edge cases to test: `n = 0` -> 1 (the empty placement is trivially
valid — state this explicitly); `n = 1` -> 1; `n = 2` -> 0; `n = 3` -> 0;
`n = 4` -> 2; `n = 8` -> 92 (a standard, checkable value — verify this by
hand or by reasoning about the well-known sequence before emitting).

Naive approach (for seed.py): generate all permutations of
`range(n)` (each permutation represents one candidate row->column
assignment, which already rules out row/column conflicts) via
`itertools.permutations`, and for each permutation check ALL pairs for
diagonal conflicts before counting it as valid — i.e. no early pruning,
full permutation generated and fully validated even when an early queen
placement already conflicts. This is fully correct, just does
`n!` work with no pruning instead of a pruned search tree.

Performance test recipe: assert `count_n_queens_solutions(9) == 352` AND
wall time < 3.0 seconds. The pruned-backtracking reference finishes in
well under 0.2s at n=9; the permutation-generate-and-fully-validate naive
approach does `9! = 362880` full permutations each with O(n^2) pairwise
diagonal checks (~1.3e7 comparisons total plus permutation-generation
overhead), which should take a few seconds in pure Python but terminate
comfortably — do NOT use n=10 or higher for the seed's naive path (10!
is 10x larger and risks a too-slow, near-suite-timeout naive run).""",
    },
}


# ── Bundle parsing (4 files) — reuse generate_hard's parser and leak gate ────

_parse_bundle_hard = _genhard._parse_bundle_hard
_tests_import_reference = _genhard._tests_import_reference
_run_seed_gate = _genhard._run_seed_gate


# ── Prompt loading ────────────────────────────────────────────────────────────

def _load_template() -> str:
    return (_HERE / "prompts" / "generator_algdepth.txt").read_text()


def _build_prompt(domain_slug: str) -> str:
    template = _load_template()
    brief = _DOMAINS[domain_slug]["brief"]
    return template.replace("{DOMAIN_BRIEF}", brief)


# ── Task ID generation ────────────────────────────────────────────────────────

def _make_task_id(domain_slug: str) -> str:
    return domain_slug


# ── Main ──────────────────────────────────────────────────────────────────────

def main(argv=None, transport=None):
    ap = argparse.ArgumentParser(
        description="Generate and coherence-gate ALGORITHMIC-DEPTH task bundles.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("--model", required=True, help="OpenRouter model ID")
    ap.add_argument(
        "--domains", default="",
        help="Comma-separated domain slugs to attempt (default: all in "
             "rotation order)",
    )
    ap.add_argument("--out", default="factory/pilot_algdepth/tasks", help="Output directory")
    ap.add_argument("--temp", type=float, default=0.6, help="Sampling temperature")
    ap.add_argument("--timeout", type=int, default=60, help="Per-suite timeout (seconds)")
    ap.add_argument(
        "--allow-unisolated", action="store_true",
        help="Run suites without namespace isolation if unavailable "
             "(default: fail closed)",
    )

    args = ap.parse_args(argv)

    if transport is None and not os.environ.get("OPENROUTER_API_KEY"):
        print("error: OPENROUTER_API_KEY not set", file=sys.stderr)
        sys.exit(2)

    isolated_state = _sandbox.ISOLATION_AVAILABLE
    if not isolated_state and not args.allow_unisolated:
        print(
            "error: namespace isolation (unshare -U -p -n --mount-proc --fork) "
            "is unavailable; refusing to run suites. Pass --allow-unisolated "
            "to explicitly accept unisolated execution.",
            file=sys.stderr,
        )
        sys.exit(2)

    domain_slugs = (
        [s.strip() for s in args.domains.split(",") if s.strip()]
        if args.domains else list(_DOMAINS.keys())
    )
    for slug in domain_slugs:
        if slug not in _DOMAINS:
            print(f"error: unknown domain slug {slug!r}; known: {list(_DOMAINS)}", file=sys.stderr)
            sys.exit(2)

    out_dir = Path(args.out)
    rejected_dir = out_dir / "_rejected"

    coherent = 0
    rejected = 0
    reject_reasons: dict[str, int] = {}

    for slug in domain_slugs:
        task_id = _make_task_id(slug)
        category = _DOMAINS[slug]["category"]
        print(f"Generating {task_id} (category={category})...", file=sys.stderr)

        transcript_path = out_dir / "_transcripts" / f"{task_id}.jsonl"
        prompt_text = _build_prompt(slug)

        try:
            raw_output = _call(
                model=args.model,
                messages=[{"role": "user", "content": prompt_text}],
                temperature=args.temp,
                call_site=f"generate_algdepth/{task_id}",
                transport=transport,
                transcript_path=transcript_path,
            )
        except APIError as exc:
            print(
                f"error: API failure for {task_id}: {exc} (model={exc.model}, site={exc.call_site})",
                file=sys.stderr,
            )
            sys.exit(1)

        bundle = _parse_bundle_hard(raw_output)

        def _reject(reason: str):
            nonlocal rejected
            reject_reasons[reason] = reject_reasons.get(reason, 0) + 1
            task_reject_dir = rejected_dir / task_id
            task_reject_dir.mkdir(parents=True, exist_ok=True)
            if bundle is not None:
                for fname, content in bundle.items():
                    fpath = task_reject_dir / fname
                    fpath.parent.mkdir(parents=True, exist_ok=True)
                    fpath.write_text(content)
            (task_reject_dir / "raw_output.txt").write_text(raw_output)
            gate_info = {
                "task_id": task_id, "category": category, "rejected_at": _now(),
                "reason": reason, "isolated": isolated_state,
                "allow_unisolated": args.allow_unisolated,
            }
            (task_reject_dir / "gate.json").write_text(json.dumps(gate_info, indent=2))
            rejected += 1
            print(f"  {task_id}: REJECT ({reason})", file=sys.stderr)

        if bundle is None:
            _reject("parse_error: could not extract required 4 files (task.md, tests/test_task.py, reference.py, seed.py) from model output")
            continue

        if _tests_import_reference(bundle["tests/test_task.py"]):
            _reject(
                "tests_import_reference: tests/test_task.py imports from "
                "`reference` instead of `solution` (prompt-compliance "
                "violation; the gate cannot distinguish a stub from a "
                "working solution in this case)"
            )
            continue

        task_work_dir = out_dir / "_gate_work" / task_id
        task_work_dir.mkdir(parents=True, exist_ok=True)
        for fname, content in bundle.items():
            fpath = task_work_dir / fname
            fpath.parent.mkdir(parents=True, exist_ok=True)
            fpath.write_text(content)

        # Gates 1-3: reused unchanged from factory.generate, against reference.py.
        passed, reason = _gen._run_gate(
            bundle, task_work_dir, timeout=args.timeout,
            allow_unisolated=args.allow_unisolated,
        )

        if passed:
            # Gate 4: seed.py must be genuinely partial (naive-fails-perf,
            # correct-on-correctness), not self-labeled.
            passed, reason = _run_seed_gate(
                bundle, task_work_dir, timeout=args.timeout,
                allow_unisolated=args.allow_unisolated,
            )

        if passed:
            task_out_dir = out_dir / task_id
            task_out_dir.mkdir(parents=True, exist_ok=True)
            for fname, content in bundle.items():
                fpath = task_out_dir / fname
                fpath.parent.mkdir(parents=True, exist_ok=True)
                fpath.write_text(content)
            (task_out_dir / "raw_output.txt").write_text(raw_output)
            meta = {
                "task_id": task_id,
                "category": category,
                "generator_model": args.model,
                "temperature": args.temp,
                "generated_at": _now(),
                "gate": "pass",
                "variant": "algdepth-v0",
                "isolated": isolated_state,
                "allow_unisolated": args.allow_unisolated,
            }
            (task_out_dir / "meta.json").write_text(json.dumps(meta, indent=2))
            coherent += 1
            print(f"  {task_id}: PASS", file=sys.stderr)
        else:
            _reject(reason)

    print(f"\nSummary: {len(domain_slugs)} requested, {coherent} coherent, {rejected} rejected")
    if reject_reasons:
        print("Reject reasons:")
        for reason, count in sorted(reject_reasons.items(), key=lambda x: -x[1]):
            print(f"  {count}x {reason}")


def _now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


if __name__ == "__main__":
    main()
