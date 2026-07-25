# Task: Topological batching of dependency graphs

Implement the following function in `solution.py`:

```python
def topological_batches(dependencies: dict[str, object]) -> list[list[str]]:
    ...
```

## Purpose

Given a dependency graph, return a deterministic sequence of execution batches. Each batch contains all tasks that can be run at the same time because all of their prerequisites have already appeared in earlier batches.

The input `dependencies` maps a task name to an iterable of prerequisite task names.

For example:

```python
topological_batches({
    "deploy": ["build", "test"],
    "build": ["checkout"],
    "test": ["checkout"],
})
```

should return:

```python
[["checkout"], ["build", "test"], ["deploy"]]
```

## Behavioral requirements

1. The function must return a `list[list[str]]`.

2. Each inner list is one execution batch.

3. A task may run in a batch only if all of its prerequisites appear in earlier batches.

4. Each batch must contain every task that is available at that point. Do not split simultaneously available tasks across multiple batches.

5. Task names inside each batch must be sorted lexicographically.

6. The result must include every task that appears either:
   - as a key in `dependencies`, or
   - as a prerequisite of another task.

7. A prerequisite does not need to appear as a key in `dependencies`; it is still included as a task with no prerequisites unless otherwise specified.

8. Duplicate prerequisite names for the same task must be ignored.

9. If `dependencies` is empty, return an empty list.

10. The function must not mutate the input dictionary or the prerequisite iterables stored in it.

11. If the graph contains a cycle, raise `ValueError`.

12. A self-dependency, such as `{"a": ["a"]}`, is considered a cycle and must raise `ValueError`.

## Invalid input behavior

Raise `TypeError` if any of the following are true:

1. `dependencies` is not a `dict`.

2. Any task name is not a `str`.

3. Any prerequisite name is not a `str`.

4. Any prerequisite collection is not iterable.

5. Any prerequisite collection is a `str` or `bytes` object. Even though strings are iterable in Python, they must not be treated as collections of task names.
