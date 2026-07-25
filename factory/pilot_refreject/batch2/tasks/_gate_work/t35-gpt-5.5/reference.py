def resolve_build_order(dependencies: dict[str, list[str]]) -> list[str]:
    if not isinstance(dependencies, dict):
        raise TypeError("dependencies must be a dict")

    prerequisites_by_task = {}

    for task, prerequisites in dependencies.items():
        if not isinstance(task, str):
            raise TypeError("task names must be strings")
        if not isinstance(prerequisites, list):
            raise TypeError("prerequisites must be lists")

        prerequisites_by_task.setdefault(task, set())

        for prerequisite in prerequisites:
            if not isinstance(prerequisite, str):
                raise TypeError("prerequisite names must be strings")
            prerequisites_by_task[task].add(prerequisite)
            prerequisites_by_task.setdefault(prerequisite, set())

    dependents_by_task = {task: set() for task in prerequisites_by_task}
    indegree_by_task = {}

    for task, prerequisites in prerequisites_by_task.items():
        indegree_by_task[task] = len(prerequisites)
        for prerequisite in prerequisites:
            dependents_by_task[prerequisite].add(task)

    ready = sorted(
        task for task, indegree in indegree_by_task.items() if indegree == 0
    )
    result = []

    while ready:
        task = ready.pop(0)
        result.append(task)

        for dependent in dependents_by_task[task]:
            indegree_by_task[dependent] -= 1
            if indegree_by_task[dependent] == 0:
                ready.append(dependent)

        ready.sort()

    if len(result) != len(prerequisites_by_task):
        raise ValueError("dependency graph contains a cycle")

    return result
