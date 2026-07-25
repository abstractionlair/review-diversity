from collections import deque


class DynamicGraph:
    def __init__(self, n: int):
        if not isinstance(n, int) or isinstance(n, bool) or n < 0:
            raise ValueError("n must be a non-negative integer")

        self._n = n
        self._adjacent = [[] for _ in range(n)]

    def _check_node(self, node: int) -> None:
        if (
            not isinstance(node, int)
            or isinstance(node, bool)
            or node < 0
            or node >= self._n
        ):
            raise IndexError("node index out of range")

    def _reaches(self, source: int, target: int) -> bool:
        if source == target:
            return True

        seen = {source}
        queue = deque([source])

        while queue:
            current = queue.popleft()
            for neighbor in self._adjacent[current]:
                if neighbor == target:
                    return True
                if neighbor not in seen:
                    seen.add(neighbor)
                    queue.append(neighbor)

        return False

    def add_edge(self, u: int, v: int) -> bool:
        self._check_node(u)
        self._check_node(v)

        if u == v:
            return False

        if self._reaches(u, v):
            return False

        self._adjacent[u].append(v)
        self._adjacent[v].append(u)
        return True

    def connected(self, u: int, v: int) -> bool:
        self._check_node(u)
        self._check_node(v)
        return self._reaches(u, v)
