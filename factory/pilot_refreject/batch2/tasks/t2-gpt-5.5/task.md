# Task: Build a dependency schedule in parallel layers

Implement the following function in Python:

```python
def build_schedule(dependencies: dict[str, list[str]]) -> list[list[str]]:
    ...
```

The function receives a dependency mapping for named tasks and returns a deterministic layered schedule. Each key in `dependencies` is a task name, and its value is a list of task names that must be completed before that task can run.

## Behavioral requirements

- Return a list of layers, where each layer is a list of task names that can run in parallel.
- A task may appear in a layer only after all of its prerequisites have appeared in earlier layers.
- Tasks with no prerequisites appear in the first possible layer.
- If multiple tasks are available in the same layer, sort that layer lexicographically.
- The returned schedule must be deterministic and independent of the original dictionary insertion order.
- If `dependencies` is empty, return an empty list.
- Prerequisite names that are mentioned in a dependency list but are not keys in `dependencies` must still be included as tasks with no prerequisites of their own.
- Duplicate prerequisite names in a task's dependency list must be ignored.
- The input object and its nested lists must not be mutated.
- If the dependency graph contains any cycle, including a task depending on itself directly, raise `ValueError`.
- Input validation:
  - If `dependencies` is not a `dict`, raise `TypeError`.
  - If any task name is not a `str`, raise `TypeError`.
  - If any prerequisite list is not a `list`, raise `TypeError`.
  - If any prerequisite name is not a `str`, raise `TypeError`.
