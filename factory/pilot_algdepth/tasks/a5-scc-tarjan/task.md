# Task: Strongly Connected Components

Implement one function in `solution.py`:

```python
def strongly_connected_components(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    ...
```

The input is a directed graph whose nodes are exactly the integers `0` through `n - 1`.

Return the graph's strongly connected components as a list of lists.

## Output canonicalization

The returned value must be canonical:

1. Sort the node ids inside each component in ascending order.
2. Sort the list of components by each component's smallest node id in ascending order.

Examples:

```python
strongly_connected_components(0, []) == []

strongly_connected_components(3, [(1, 1)]) == [[0], [1], [2]]

strongly_connected_components(
    4,
    [(0, 1), (1, 0), (2, 3), (3, 2), (1, 2)],
) == [[0, 1], [2, 3]]
```

## Required behavior and edge cases

- `n = 0` returns `[]`.
- A node with no incident edges is its own singleton SCC.
- A self-loop does not merge a node with anything else; a node with only an edge to itself is still a singleton SCC.
- A single directed cycle containing all nodes is one SCC containing all nodes.
- A fully disconnected graph returns `n` singleton components.
- Duplicate edges must not affect the result.
- In a DAG, every node is its own SCC.
- Component ordering must follow the canonical rule above, not DFS/discovery order.
- If `n < 0`, raise `ValueError`.
- If any edge endpoint is outside `0..n-1`, raise `ValueError`.

## Complexity and implementation requirement

The SCC computation must run in `O(n + len(edges))` time and use `O(n + len(edges))` auxiliary space.

Use an iterative graph algorithm with an explicit stack, such as iterative Kosaraju or iterative Tarjan. Do not rely on recursive DFS: the performance test uses a graph whose natural DFS depth is far beyond Python's default recursion limit.

The test suite includes a wall-clock performance test using a single directed cycle with:

```python
n = 5000
edges = [(i, (i + 1) % 5000) for i in range(5000)]
```

The expected result is `[list(range(5000))]`, and the call must finish in under `2.0` seconds.
