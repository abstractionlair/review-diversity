import heapq


__all__ = ["build_order"]


def build_order(dependencies: dict[str, list[str]]) -> list[str]:
    if not isinstance(dependencies, dict):
        raise TypeError("dependencies must be a dict")

    nodes: set[str] = set()

    for item, prerequisites in dependencies.items():
        if not isinstance(item, str):
            raise TypeError("dependency keys must be strings")
        if not isinstance(prerequisites, list):
            raise TypeError("dependency values must be lists")

        nodes.add(item)

        for prerequisite in prerequisites:
            if not isinstance(prerequisite, str):
                raise TypeError("prerequisites must be strings")
            nodes.add(prerequisite)

    adjacency: dict[str, set[str]] = {node: set() for node in nodes}
    indegree: dict[str, int] = {node: 0 for node in nodes}

    for item, prerequisites in dependencies.items():
        for prerequisite in set(prerequisites):
            if item not in adjacency[prerequisite]:
                adjacency[prerequisite].add(item)
                indegree[item] += 1

    available = [node for node in nodes if indegree[node] == 0]
    heapq.heapify(available)

    result: list[str] = []

    while available:
        node = heapq.heappop(available)
        result.append(node)

        for dependent in adjacency[node]:
            indegree[dependent] -= 1
            if indegree[dependent] == 0:
                heapq.heappush(available, dependent)

    if len(result) != len(nodes):
        raise ValueError("cycle detected")

    return result
