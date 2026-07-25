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

    visited = [False] * n
    finish_order = []

    for start in range(n):
        if visited[start]:
            continue

        visited[start] = True
        stack = [(start, 0)]

        while stack:
            node, next_index = stack[-1]

            if next_index < len(graph[node]):
                neighbor = graph[node][next_index]
                stack[-1] = (node, next_index + 1)

                if not visited[neighbor]:
                    visited[neighbor] = True
                    stack.append((neighbor, 0))
            else:
                finish_order.append(node)
                stack.pop()

    component_id = [-1] * n
    component_count = 0

    for start in reversed(finish_order):
        if component_id[start] != -1:
            continue

        stack = [start]
        component_id[start] = component_count

        while stack:
            node = stack.pop()

            for neighbor in reverse_graph[node]:
                if component_id[neighbor] == -1:
                    component_id[neighbor] = component_count
                    stack.append(neighbor)

        component_count += 1

    buckets = [[] for _ in range(component_count)]
    for node in range(n):
        buckets[component_id[node]].append(node)

    result = []
    emitted = [False] * component_count

    for node in range(n):
        cid = component_id[node]
        if not emitted[cid]:
            result.append(buckets[cid])
            emitted[cid] = True

    return result
