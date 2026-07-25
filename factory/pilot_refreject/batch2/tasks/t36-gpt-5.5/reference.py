from collections.abc import Iterable as _Iterable
import heapq as _heapq

__all__ = ["resolve_build_order"]


def resolve_build_order(dependencies: dict[str, _Iterable[str]]) -> list[str]:
    if not isinstance(dependencies, dict):
        raise TypeError("dependencies must be a dict")

    nodes: set[str] = set()
    prerequisite_sets: dict[str, set[str]] = {}

    for target, prerequisites in dependencies.items():
        if not isinstance(target, str):
            raise TypeError("all targets must be strings")

        if isinstance(prerequisites, (str, bytes)) or not isinstance(prerequisites, _Iterable):
            raise TypeError("prerequisites must be an iterable of strings")

        nodes.add(target)
        unique_prerequisites: set[str] = set()

        for prerequisite in prerequisites:
            if not isinstance(prerequisite, str):
                raise TypeError("all prerequisites must be strings")
            unique_prerequisites.add(prerequisite)
            nodes.add(prerequisite)

        prerequisite_sets[target] = unique_prerequisites

    dependents: dict[str, list[str]] = {node: [] for node in nodes}
    indegree: dict[str, int] = {node: 0 for node in nodes}

    for target, prerequisites in prerequisite_sets.items():
        indegree[target] += len(prerequisites)
        for prerequisite in prerequisites:
            dependents[prerequisite].append(target)

    available = [node for node, degree in indegree.items() if degree == 0]
    _heapq.heapify(available)

    order: list[str] = []

    while available:
        node = _heapq.heappop(available)
        order.append(node)

        for dependent in dependents[node]:
            indegree[dependent] -= 1
            if indegree[dependent] == 0:
                _heapq.heappush(available, dependent)

    if len(order) != len(nodes):
        raise ValueError("dependency graph contains a cycle")

    return order
