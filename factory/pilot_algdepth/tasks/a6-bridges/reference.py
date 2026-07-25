def find_bridges(n: int, edges: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not isinstance(n, int) or n < 0:
        raise ValueError("n must be a nonnegative integer")
    if not isinstance(edges, list):
        raise ValueError("edges must be a list")

    adjacency = [[] for _ in range(n)]

    for edge_id, edge in enumerate(edges):
        if not isinstance(edge, (tuple, list)) or len(edge) != 2:
            raise ValueError("each edge must contain exactly two endpoints")
        u, v = edge
        if not isinstance(u, int) or not isinstance(v, int):
            raise ValueError("edge endpoints must be integers")
        if not (0 <= u < n) or not (0 <= v < n):
            raise ValueError("edge endpoints out of range")

        adjacency[u].append((v, edge_id))
        if u != v:
            adjacency[v].append((u, edge_id))
        else:
            adjacency[v].append((u, edge_id))

    discovery = [-1] * n
    low = [0] * n
    parent = [-1] * n
    parent_edge = [-1] * n
    bridges = []
    time_counter = 0

    for root in range(n):
        if discovery[root] != -1:
            continue

        discovery[root] = time_counter
        low[root] = time_counter
        time_counter += 1

        stack = [(root, 0)]

        while stack:
            node, next_index = stack[-1]

            if next_index < len(adjacency[node]):
                neighbor, edge_id = adjacency[node][next_index]
                stack[-1] = (node, next_index + 1)

                if edge_id == parent_edge[node]:
                    continue

                if discovery[neighbor] == -1:
                    parent[neighbor] = node
                    parent_edge[neighbor] = edge_id
                    discovery[neighbor] = time_counter
                    low[neighbor] = time_counter
                    time_counter += 1
                    stack.append((neighbor, 0))
                else:
                    if discovery[neighbor] < low[node]:
                        low[node] = discovery[neighbor]
            else:
                stack.pop()
                p = parent[node]
                if p != -1:
                    if low[node] < low[p]:
                        low[p] = low[node]
                    if low[node] > discovery[p]:
                        bridges.append((min(node, p), max(node, p)))

    bridges.sort()
    return bridges
