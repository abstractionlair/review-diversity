# Task: Schedule tasks into dependency batches

Implement the following function in `solution.py`:

```python
from collections.abc import Iterable

def schedule_batches(dependencies: dict[str, Iterable[str]]) -> list[list[str]]:
    ...
```

The input describes tasks and their prerequisites. Each key in `dependencies` is a task name, and its value is an iterable of task names that must be completed before that task can run.

Return a list of batches. Each batch is a list of task names that can be run at the same time after all tasks in earlier batches have completed.

## Behavioral requirements

- Task names are strings.
- The input must be a `dict`.
- Each dictionary key must be a `str`.
- Each prerequisite collection must be an iterable of strings.
- A prerequisite collection itself must not be a `str` or `bytes`, because those would be ambiguous as collections of task names.
- Each prerequisite name must be a `str`.
- If any input type rule above is violated, raise `TypeError`.
- Tasks that appear only as prerequisites, and not as keys in `dependencies`, must still be included in the output.
- Duplicate prerequisite names for the same task must be treated as a single prerequisite.
- If `dependencies` is empty, return an empty list.
- A task with no prerequisites may appear in the first batch.
- A task may appear in a batch only after all of its prerequisites have appeared in earlier batches.
- Every task must appear exactly once in the output.
- Within each batch, task names must be sorted in ascending lexicographic order.
- Batches must be produced in dependency order: after each batch is completed, include all tasks whose remaining prerequisites are now satisfied.
- If the dependency graph contains a cycle, including a self-dependency, raise `ValueError`.
