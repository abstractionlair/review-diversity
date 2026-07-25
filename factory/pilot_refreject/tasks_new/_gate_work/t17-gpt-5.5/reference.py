def topological_batches(dependencies: dict[str, object]) -> list[list[str]]:
    if not isinstance(dependencies, dict):
        raise TypeError("dependencies must be a dict")

    prerequisite_map = {}
    all_tasks = set()

    for task, prerequisites in dependencies.items():
        if not isinstance(task, str):
            raise TypeError("task names must be strings")

        if isinstance(prerequisites, (str, bytes)):
            raise TypeError("prerequisite collection must not be a string or bytes")

        try:
            iterator = iter(prerequisites)
        except TypeError as exc:
            raise TypeError("prerequisite collection must be iterable") from exc

        all_tasks.add(task)
        unique_prerequisites = set()

        for prerequisite in iterator:
            if not isinstance(prerequisite, str):
                raise TypeError("prerequisite names must be strings")
            unique_prerequisites.add(prerequisite)
            all_tasks.add(prerequisite)

        prerequisite_map[task] = unique_prerequisites

    for task in all_tasks:
        prerequisite_map.setdefault(task, set())

    dependents = {task: set() for task in all_tasks}
    remaining_prerequisites = {}

    for task, prerequisites in prerequisite_map.items():
        remaining_prerequisites[task] = set(prerequisites)
        for prerequisite in prerequisites:
            dependents[prerequisite].add(task)

    processed = set()
    available = sorted(
        task for task in all_tasks if not remaining_prerequisites[task]
    )
    batches = []

    while available:
        batch = available
        batches.append(batch)

        for task in batch:
            processed.add(task)

        for task in batch:
            for dependent in dependents[task]:
                remaining_prerequisites[dependent].discard(task)

        available = sorted(
            task
            for task in all_tasks
            if task not in processed and not remaining_prerequisites[task]
        )

    if len(processed) != len(all_tasks):
        raise ValueError("cycle detected")

    return batches
