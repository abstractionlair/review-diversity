def build_order_batches(dependencies: dict[str, list[str]]) -> list[list[str]]:
    if not isinstance(dependencies, dict):
        raise TypeError("dependencies must be a dict")

    all_items = set()
    prereqs_by_item = {}

    for item, prereqs in dependencies.items():
        if not isinstance(item, str):
            raise TypeError("all dependency keys must be strings")
        if not isinstance(prereqs, list):
            raise TypeError("all dependency values must be lists")

        unique_prereqs = set()
        for prereq in prereqs:
            if not isinstance(prereq, str):
                raise TypeError("all prerequisites must be strings")
            unique_prereqs.add(prereq)

        all_items.add(item)
        all_items.update(unique_prereqs)
        prereqs_by_item[item] = unique_prereqs

    for item in all_items:
        prereqs_by_item.setdefault(item, set())

    dependents_by_prereq = {item: set() for item in all_items}
    remaining_prereq_count = {}

    for item, prereqs in prereqs_by_item.items():
        remaining_prereq_count[item] = len(prereqs)
        for prereq in prereqs:
            dependents_by_prereq[prereq].add(item)

    available = {item for item, count in remaining_prereq_count.items() if count == 0}
    completed = set()
    batches = []

    while available:
        batch = sorted(available)
        batches.append(batch)

        available = set()
        for item in batch:
            completed.add(item)
            for dependent in dependents_by_prereq[item]:
                remaining_prereq_count[dependent] -= 1
                if remaining_prereq_count[dependent] == 0:
                    available.add(dependent)

    if len(completed) != len(all_items):
        raise ValueError("dependency graph contains a cycle")

    return batches


__all__ = ["build_order_batches"]
