def plan_build_batches(dependencies: dict[str, set[str]]) -> list[list[str]]:
    all_targets = set(dependencies.keys())
    for prereqs in dependencies.values():
        all_targets.update(prereqs)

    remaining = {
        target: set(dependencies.get(target, set()))
        for target in all_targets
    }

    built: set[str] = set()
    batches: list[list[str]] = []

    while remaining:
        ready = sorted(
            target
            for target, prereqs in remaining.items()
            if prereqs.issubset(built)
        )

        if not ready:
            raise ValueError("cycle detected")

        batches.append(ready)

        for target in ready:
            built.add(target)
            del remaining[target]

    return batches


__all__ = ["plan_build_batches"]
