def schedule_batches(dependencies):
    from collections.abc import Iterable

    if not isinstance(dependencies, dict):
        raise TypeError("dependencies must be a dict")

    all_tasks = set()
    prereqs_by_task = {}

    for task, prereqs in dependencies.items():
        if not isinstance(task, str):
            raise TypeError("task names must be strings")
        if isinstance(prereqs, (str, bytes)) or not isinstance(prereqs, Iterable):
            raise TypeError("prerequisites must be an iterable of strings")

        prereq_set = set()
        for prereq in prereqs:
            if not isinstance(prereq, str):
                raise TypeError("prerequisite names must be strings")
            prereq_set.add(prereq)
            all_tasks.add(prereq)

        all_tasks.add(task)
        prereqs_by_task[task] = prereq_set

    for task in all_tasks:
        prereqs_by_task.setdefault(task, set())

    dependents_by_prereq = {task: set() for task in all_tasks}
    remaining_prereq_count = {}

    for task, prereqs in prereqs_by_task.items():
        remaining_prereq_count[task] = len(prereqs)
        for prereq in prereqs:
            dependents_by_prereq[prereq].add(task)

    ready = sorted(task for task in all_tasks if remaining_prereq_count[task] == 0)
    result = []
    scheduled_count = 0

    while ready:
        batch = ready
        result.append(batch)
        scheduled_count += len(batch)

        next_ready = []
        for completed in batch:
            for dependent in dependents_by_prereq[completed]:
                remaining_prereq_count[dependent] -= 1
                if remaining_prereq_count[dependent] == 0:
                    next_ready.append(dependent)

        ready = sorted(next_ready)

    if scheduled_count != len(all_tasks):
        raise ValueError("dependency graph contains a cycle")

    return result
