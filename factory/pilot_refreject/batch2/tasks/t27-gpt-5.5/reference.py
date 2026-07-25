from __future__ import annotations


def schedule_batches(dependencies: "Mapping[str, Iterable[str]]") -> list[list[str]]:
    from collections.abc import Iterable, Mapping

    if not isinstance(dependencies, Mapping):
        raise TypeError("dependencies must be a mapping")

    graph: dict[str, set[str]] = {}
    all_tasks: set[str] = set()

    for task, deps in dependencies.items():
        if not isinstance(task, str):
            raise TypeError("task names must be strings")

        if isinstance(deps, (str, bytes)) or not isinstance(deps, Iterable):
            raise TypeError("dependency values must be non-string iterables")

        all_tasks.add(task)
        dep_set: set[str] = set()

        for dep in deps:
            if not isinstance(dep, str):
                raise TypeError("dependency names must be strings")
            dep_set.add(dep)
            all_tasks.add(dep)

        graph[task] = dep_set

    for task in all_tasks:
        graph.setdefault(task, set())

    remaining = {task: set(deps) for task, deps in graph.items()}
    scheduled: set[str] = set()
    result: list[list[str]] = []

    while remaining:
        available = sorted(
            task
            for task, deps in remaining.items()
            if deps.issubset(scheduled)
        )

        if not available:
            raise ValueError("dependency graph contains a cycle")

        result.append(available)

        for task in available:
            del remaining[task]

        scheduled.update(available)

    return result
