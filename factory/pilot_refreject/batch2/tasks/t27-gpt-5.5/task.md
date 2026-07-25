# Task: Schedule tasks into dependency batches

Implement the following function:

```python
from collections.abc import Iterable, Mapping

def schedule_batches(dependencies: Mapping[str, Iterable[str]]) -> list[list[str]]:
    ...
```

The function receives a dependency graph for named tasks and returns a deterministic batch schedule.

Each key in `dependencies` is a task name. Its value is an iterable of task names that must be completed before that task can run.

For example:

```python
schedule_batches({
    "deploy": ["test"],
    "test": ["build"],
    "build": [],
})
```

must return:

```python
[["build"], ["test"], ["deploy"]]
```

because `build` has no prerequisites, `test` depends on `build`, and `deploy` depends on `test`.

## Behavioral requirements

- Return a `list[list[str]]`.
- Each inner list is one batch of tasks that can run at the same time.
- A task may appear in a batch only if all of its dependencies appeared in earlier batches.
- Dependencies satisfied by another task in the same batch do **not** count; they must be in an earlier batch.
- In each batch, include every currently available unscheduled task.
- Tasks inside each batch must be sorted lexicographically.
- The returned batches must be deterministic regardless of the input mapping's insertion order.
- If `dependencies` is empty, return an empty list.
- If a task is mentioned as a dependency but is not present as a key in `dependencies`, treat it as a task with no dependencies.
- Duplicate dependency names in a dependency iterable have no extra effect.
- Dependency values may be any iterable of strings, such as lists, tuples, sets, or generators.
- The function must not mutate the input mapping or any mutable dependency values inside it.

## Error behavior

Raise `TypeError` if:

- `dependencies` is not a mapping.
- Any task name key is not a string.
- Any dependency name is not a string.
- Any dependency value is not iterable.
- Any dependency value is itself a `str` or `bytes` object. Even though these are iterable in Python, they must not be accepted as dependency collections.

Raise `ValueError` if the dependency graph contains a cycle. A self-dependency counts as a cycle.
