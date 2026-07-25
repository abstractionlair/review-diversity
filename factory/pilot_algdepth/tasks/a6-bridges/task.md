# Task: Find Bridges in an Undirected Graph

Implement the following function in `solution.py`:

```python
def find_bridges(n: int, edges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    ...
```

## Behavior

Given an undirected graph with nodes numbered `0` through `n - 1`, return all **bridges** in the graph.

A bridge is an edge whose removal increases the number of connected components in the graph.

Each input edge is given once in `edges`. Because the graph is undirected, `(u, v)` and `(v, u)` represent the same unordered connection.

Return value:

- Return a list of bridge edges.
- Each returned edge must be normalized as `(min(u, v), max(u, v))`.
- The returned list must be sorted in ascending lexicographic order.
- Self-loops, such as `(u, u)`, are never bridges and must not be returned.

## Important multigraph rule

The graph may contain duplicate/parallel edges between the same two nodes.

If the same unordered pair appears more than once, removing just one copy still leaves the other copy connecting those nodes. Therefore, neither copy is a bridge merely by being the only connection in a simple-graph view.

Examples:

```python
find_bridges(2, [(0, 1)]) == [(0, 1)]

find_bridges(2, [(0, 1), (1, 0)]) == []
```

## Invalid input

Raise `ValueError` if:

- `n` is not an integer or is negative.
- Any edge is not a 2-item tuple/list.
- Any edge endpoint is not an integer.
- Any edge endpoint is outside the range `0 <= endpoint < n`.

## Required complexity

Your implementation must run in **O(V + E)** time, where `V == n` and `E == len(edges)`.

Use an iterative algorithm with an explicit stack, not recursive DFS. The performance test includes a graph large enough that recursive implementations may hit recursion-depth limits.

A standard acceptable approach is Tarjan's bridge-finding algorithm using DFS discovery times and low-link values, with edge IDs so that parallel edges are handled correctly.

## Performance test scale

The test suite includes a deterministic “chain of triangles” graph:

- 1500 triangles
- `n = 4500`
- about 6000 edges
- exactly 1499 bridges connecting consecutive triangles

The required implementation must return the exact bridge list for this graph in under **2.0 seconds**.
