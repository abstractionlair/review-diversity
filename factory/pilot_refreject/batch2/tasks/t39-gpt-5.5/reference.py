def schedule_batches(tasks: dict[str, list[str]]) -> list[list[str]]:
    if not isinstance(tasks, dict):
        raise TypeError("tasks must be a dict")

    prerequisites: dict[str, set[str]] = {}

    for task, prereq_list in tasks.items():
        if not isinstance(task, str):
            raise TypeError("task names must be strings")
        if not isinstance(prereq_list, list):
            raise TypeError("prerequisites must be lists")

        prereq_set: set[str] = set()
        for prereq in prereq_list:
            if not isinstance(prereq, str):
                raise TypeError("prerequisite names must be strings")
            prereq_set.add(prereq)

        prerequisites[task] = prereq_set

    for prereq_set in list(prerequisites.values()):
        for prereq in prereq_set:
            prerequisites.setdefault(prereq, set())

    completed: set[str] = set()
    remaining: set[str] = set(prerequisites)
    batches: list[list[str]] = []

    while remaining:
        ready = sorted(
            task
            for task in remaining
            if prerequisites[task].issubset(completed)
        )

        if not ready:
            raise ValueError("dependency graph contains a cycle")

        batches.append(ready)
        completed.update(ready)
        remaining.difference_update(ready)

    return batches


__all__ = ["schedule_batches"]
