def dependency_batches(dependencies: dict[str, list[str] | set[str] | tuple[str, ...]]) -> list[list[str]]:
    prereqs: dict[str, set[str]] = {}

    for item, item_prereqs in dependencies.items():
        prereqs.setdefault(item, set()).update(item_prereqs)
        for prereq in item_prereqs:
            prereqs.setdefault(prereq, set())

    remaining = set(prereqs)
    completed: set[str] = set()
    batches: list[list[str]] = []

    while remaining:
        ready = sorted(
            item for item in remaining
            if prereqs[item].issubset(completed)
        )

        if not ready:
            raise ValueError("cycle detected")

        batches.append(ready)

        for item in ready:
            remaining.remove(item)
        completed.update(ready)

    return batches


__all__ = ["dependency_batches"]
