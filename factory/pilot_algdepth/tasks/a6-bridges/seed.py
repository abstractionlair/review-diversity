def find_bridges(n: int, edges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not isinstance(n, int) or n < 0:
        raise ValueError("n must be a nonnegative integer")
    if not isinstance(edges, list):
        raise ValueError("edges must be a list")

    checked_edges = []
    for edge in edges:
        if not isinstance(edge, (tuple, list)) or len(edge) != 2:
            raise ValueError("each edge must contain exactly two endpoints")
        u, v = edge
        if not isinstance(u, int) or not isinstance(v, int):
            raise ValueError("edge endpoints must be integers")
        if not (0 <= u < n) or not (0 <= v < n):
            raise ValueError("edge endpoints out of range")
        checked_edges.append((u, v))

    answer = []

    for removed_index, (start, target) in enumerate(checked_edges):
        if start == target:
            continue

        adjacency = [[] for _ in range(n)]
        for edge_index, (u, v) in enumerate(checked_edges):
            if edge_index == removed_index:
                continue
            adjacency[u].append(v)
            if u != v:
                adjacency[v].append(u)
            else:
                adjacency[v].append(u)

        seen = [False] * n
        stack = [start]
        seen[start] = True

        while stack:
            node = stack.pop()
            for neighbor in adjacency[node]:
                if not seen[neighbor]:
                    seen[neighbor] = True
                    stack.append(neighbor)

        if not seen[target]:
            edge = (min(start, target), max(start, target))
            if edge not in answer:
                answer.append(edge)

    answer.sort()
    return answer
