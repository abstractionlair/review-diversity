def build_schedule(dependencies: dict[str, list[str]]) -> list[list[str]]:
    if not isinstance(dependencies, dict):
        raise TypeError("dependencies must be a dict")

    prerequisite_sets: dict[str, set[str]] = {}

    for task, prereqs in dependencies.items():
        if not isinstance(task, str):
            raise TypeError("task names must be strings")
        if not isinstance(prereqs, list):
            raise TypeError("prerequisites must be provided as lists")

        task_prereqs: set[str] = set()
        for prereq in prereqs:
            if not isinstance(prereq, str):
                raise TypeError("prerequisite names must be strings")
            task_prereqs.add(prereq)

        prerequisite_sets[task] = task_prereqs

    all_tasks = set(prerequisite_sets)
    for prereqs in prerequisite_sets.values():
        all_tasks.update(prereqs)

    for task in all_tasks:
        prerequisite_sets.setdefault(task, set())

    dependents: dict[str, set[str]] = {task: set() for task in all_tasks}
    remaining_prereq_count: dict[str, int] = {}

    for task, prereqs in prerequisite_sets.items():
        remaining_prereq_count[task] = len(prereqs)
        for prereq in prereqs:
            dependents[prereq].add(task)

    ready = sorted(task for task, count in remaining_prereq_count.items() if count == 0)
    schedule: list[list[str]] = []
    processed_count = 0

    while ready:
        layer = ready
        schedule.append(layer)
        processed_count += len(layer)

        next_ready: list[str] = []
        for task in layer:
            for dependent in dependents[task]:
                remaining_prereq_count[dependent] -= 1
                if remaining_prereq_count[dependent] == 0:
                    next_ready.append(dependent)

        ready = sorted(next_ready)

    if processed_count != len(all_tasks):
        raise ValueError("dependency graph contains a cycle")

    return schedule


__all__ = ["build_schedule"]
