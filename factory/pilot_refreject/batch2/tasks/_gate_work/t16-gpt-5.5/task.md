# Task: Deterministic Topological Task Scheduler

Implement a function that returns a valid execution order for named tasks with prerequisite relationships.

## Signature

```python
def schedule_tasks(tasks: list[str], dependencies: list[tuple[str, str]]) -> list[str]:
    ...
```

## Inputs

- `tasks`: a list of task names. Each task name is a string.
- `dependencies`: a list of `(prerequisite, dependent)` pairs.
  - A pair `("a", "b")` means task `"a"` must appear before task `"b"` in the returned order.

## Return value

Return a `list[str]` containing every task from `tasks` exactly once, in an order that satisfies all dependencies.

## Behavioral requirements

1. If `tasks` is empty and `dependencies` is empty, return an empty list.
2. If there are no dependencies, return all tasks sorted in lexicographic order.
3. Tasks that are not mentioned in any dependency must still be included in the result.
4. Every `(prerequisite, dependent)` pair must be respected: the prerequisite must appear earlier than the dependent.
5. When more than one task is currently available to schedule, choose the lexicographically smallest available task next.
   - A task is available when all of its prerequisites have already been scheduled.
   - This tie-breaking rule applies repeatedly as tasks become available, not just once at the beginning.
6. Duplicate dependency pairs represent the same dependency and must not cause extra blocking.
7. If `tasks` contains duplicate task names, raise `ValueError`.
8. If any dependency mentions a task name that is not present in `tasks`, raise `ValueError`.
9. If the dependency graph contains a cycle, raise `ValueError`.
   - A self-dependency such as `("a", "a")` is considered a cycle.
