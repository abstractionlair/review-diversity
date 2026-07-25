# Task: Dynamic cycle-avoiding undirected graph

Implement a small class named `DynamicGraph` in `solution.py`.

```python
class DynamicGraph:
    def __init__(self, n: int):
        ...

    def add_edge(self, u: int, v: int) -> bool:
        ...

    def connected(self, u: int, v: int) -> bool:
        ...
```

## Behavior

`DynamicGraph(n)` creates an undirected graph with nodes numbered `0` through `n - 1` and no edges.

The graph must remain acyclic: every accepted edge is added only if it connects two currently disconnected components.

### `add_edge(self, u: int, v: int) -> bool`

Attempts to add the undirected edge `(u, v)`.

- If `u` and `v` are already connected, the edge would create a cycle, so:
  - do **not** add the edge
  - return `False`
- If `u` and `v` are not connected:
  - add the edge
  - return `True`
- A self-loop `add_edge(u, u)` always returns `False` for a valid node `u`, because a node is trivially connected to itself.
- Re-adding an edge that was already accepted earlier returns `False`.
- Adding a non-direct edge that closes a longer cycle also returns `False`.

### `connected(self, u: int, v: int) -> bool`

Returns whether `u` and `v` are currently in the same connected component.

- `connected(u, u)` returns `True` for any valid node `u`.
- Nodes in different components return `False` until accepted `add_edge` calls join those components.

## Input validation

- `n` must be an `int`, must not be a `bool`, and must be non-negative.
  - Otherwise, `__init__` must raise `ValueError`.
- Endpoint arguments `u` and `v` must be `int`, must not be `bool`, and must satisfy `0 <= value < n`.
  - Otherwise, `add_edge` and `connected` must raise `IndexError`.

## Complexity requirement

Each `add_edge` and `connected` call must run in near-constant amortized time: `O(alpha(n))` using a disjoint-set / union-find data structure with path compression and union by rank or size.

Do **not** perform a fresh BFS or DFS reachability search for each operation.

## Performance test scale

The test suite includes a deterministic performance test with:

- `n = 4000`
- exactly `8000` calls to `add_edge`
- first, 2000 disjoint pair edges
- then, 1999 bridge edges forming a spanning tree
- then, 4001 repeated cycle-closing attempts between the endpoints of that tree

The expected number of successful `add_edge` calls is `3999`.

A correct union-find implementation should finish this operation sequence well under the required threshold. The test asserts the sequence completes in under `2.0` seconds.
