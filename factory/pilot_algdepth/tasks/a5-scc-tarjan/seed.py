def strongly_connected_components(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    if n < 0:
        raise ValueError("n must be non-negative")

    graph = [[] for _ in range(n)]
    reverse_graph = [[] for _ in range(n)]

    for edge in edges:
        if len(edge) != 2:
            raise ValueError("each edge must have two endpoints")
        u, v = edge
        if u < 0 or u >= n or v < 0 or v >= n:
            raise ValueError("edge endpoint out of range")
        graph[u].append(v)
        reverse_graph[v].append(u)

    assigned = [False] * n
    components = []

    for node in range(n):
        forward = _collect(graph, node)
        backward = _collect(reverse_graph, node)

        if assigned[node]:
            continue

        component = []
        for other in range(n):
            if forward[other] and backward[other]:
                component.append(other)

        for other in component:
            assigned[other] = True

        components.append(component)

    return components


def _collect(graph, start):
    seen = [False] * len(graph)
    seen[start] = True
    stack = [start]

    while stack:
        node = stack.pop()
        for neighbor in graph[node]:
            if not seen[neighbor]:
                seen[neighbor] = True
                stack.append(neighbor)

    return seen
