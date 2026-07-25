class DynamicGraph:
    def __init__(self, n: int):
        if not isinstance(n, int) or isinstance(n, bool) or n < 0:
            raise ValueError("n must be a non-negative integer")

        self._parent = list(range(n))
        self._size = [1] * n

    def _check_node(self, node: int) -> None:
        if (
            not isinstance(node, int)
            or isinstance(node, bool)
            or node < 0
            or node >= len(self._parent)
        ):
            raise IndexError("node index out of range")

    def _find(self, node: int) -> int:
        parent = self._parent
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def add_edge(self, u: int, v: int) -> bool:
        self._check_node(u)
        self._check_node(v)

        if u == v:
            return False

        root_u = self._find(u)
        root_v = self._find(v)

        if root_u == root_v:
            return False

        if self._size[root_u] < self._size[root_v]:
            root_u, root_v = root_v, root_u

        self._parent[root_v] = root_u
        self._size[root_u] += self._size[root_v]
        return True

    def connected(self, u: int, v: int) -> bool:
        self._check_node(u)
        self._check_node(v)
        return self._find(u) == self._find(v)
