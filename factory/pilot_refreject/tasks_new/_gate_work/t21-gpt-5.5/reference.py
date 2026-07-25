import heapq


def schedule_tasks(tasks: list[str], dependencies: list[tuple[str, str]]) -> list[str]:
    if not isinstance(tasks, list):
        raise TypeError("tasks must be a list")

    for task in tasks:
        if not isinstance(task, str):
            raise TypeError("all tasks must be strings")

    if len(set(tasks)) != len(tasks):
        raise ValueError("task names must be unique")

    if not isinstance(dependencies, list):
        raise TypeError("dependencies must be a list")

    task_set = set(tasks)
    original_index = {task: index for index, task in enumerate(tasks)}

    adjacency = {task: set() for task in tasks}
    indegree = {task: 0 for task in tasks}

    for dependency in dependencies:
        if (
            not isinstance(dependency, tuple)
            or len(dependency) != 2
            or not isinstance(dependency[0], str)
            or not isinstance(dependency[1], str)
        ):
            raise TypeError("each dependency must be a 2-item tuple of strings")

        before, after = dependency

        if before not in task_set or after not in task_set:
            raise ValueError("dependency mentions an unknown task")

        if after not in adjacency[before]:
            adjacency[before].add(after)
            indegree[after] += 1

    available = [
        original_index[task]
        for task in tasks
        if indegree[task] == 0
    ]
    heapq.heapify(available)

    result = []

    while available:
        task_index = heapq.heappop(available)
        task = tasks[task_index]
        result.append(task)

        for dependent in adjacency[task]:
            indegree[dependent] -= 1
            if indegree[dependent] == 0:
                heapq.heappush(available, original_index[dependent])

    if len(result) != len(tasks):
        raise ValueError("dependency cycle detected")

    return result
