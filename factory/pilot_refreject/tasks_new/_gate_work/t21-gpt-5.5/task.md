# Task: Deterministic task scheduling with dependencies

Implement a function:

```python
def schedule_tasks(tasks: list[str], dependencies: list[tuple[str, str]]) -> list[str]:
    ...
```

The function must return a deterministic ordering of task names such that every dependency constraint is satisfied.

Each dependency is a pair `(before, after)`, meaning task `before` must appear earlier in the returned list than task `after`.

## Behavioral requirements

- `tasks` must be a `list` of strings.
- Every task name in `tasks` must be unique.
- `dependencies` must be a `list`.
- Every dependency must be a 2-item `tuple` whose two items are strings.
- Every task mentioned in a dependency must exist in `tasks`.
- The returned list must contain every task from `tasks` exactly once.
- If `tasks` is empty, return an empty list.
- If `dependencies` is empty, return the tasks in their original order.
- If more than one task is eligible to be scheduled at the same time, choose the one that appears earliest in the original `tasks` list.
- Duplicate dependency pairs must be treated as a single dependency and must not affect the result.
- Dependencies may be supplied in any order.
- A self-dependency, such as `("a", "a")`, is a cycle.
- Any dependency cycle must raise `ValueError`.
- If `tasks` is not a list, raise `TypeError`.
- If any item in `tasks` is not a string, raise `TypeError`.
- If `tasks` contains duplicate names, raise `ValueError`.
- If `dependencies` is not a list, raise `TypeError`.
- If any dependency is not a 2-item tuple of strings, raise `TypeError`.
- If a dependency mentions a task that is not in `tasks`, raise `ValueError`.

## Return type

Return a `list[str]`.

## Error behavior

Invalid input types must raise `TypeError`.

Invalid task/dependency values, including duplicate task names, unknown task names in dependencies, and cycles, must raise `ValueError`.
