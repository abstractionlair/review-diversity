__all__ = ["schedule_tasks"]


def schedule_tasks(tasks: list[str], dependencies: list[tuple[str, str]]) -> list[str]:
    if len(set(tasks)) != len(tasks):
        raise ValueError("duplicate task names are not allowed")

    task_set = set(tasks)
    adjacency = {task: set() for task in tasks}
    indegree = {task: 0 for task in tasks}

    seen_dependencies = set()
    for prerequisite, dependent in dependencies:
        if prerequisite not in task_set or dependent not in task_set:
            raise ValueError("dependency mentions an unknown task")

        dependency = (prerequisite, dependent)
        if dependency in seen_dependencies:
            continue
        seen_dependencies.add(dependency)

        adjacency[prerequisite].add(dependent)
        indegree[dependent] += 1

    available = sorted(task for task in tasks if indegree[task] == 0)
    result = []

    while available:
        current = available.pop(0)
        result.append(current)

        for dependent in adjacency[current]:
            indegree[dependent] -= 1
            if indegree[dependent] == 0:
                available.append(dependent)

        available.sort()

    if len(result) != len(tasks):
        raise ValueError("dependency graph contains a cycle")

    return result
