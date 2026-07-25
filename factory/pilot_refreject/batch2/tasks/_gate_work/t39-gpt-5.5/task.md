# Task: Schedule tasks into dependency batches

Implement a function that groups tasks into execution batches based on prerequisites.

## Function signature

```python
def schedule_batches(tasks: dict[str, list[str]]) -> list[list[str]]:
    ...
```

## Description

Given a mapping from task names to the list of tasks that must be completed before each task can run, return a list of batches. Each batch is a list of task names that can be run in parallel after all tasks in earlier batches have completed.

A task is ready for a batch when all of its prerequisites are already completed.

## Behavioral requirements

1. `tasks` must be a `dict`.
   - If `tasks` is not a `dict`, raise `TypeError`.

2. Every key in `tasks` must be a `str`.
   - If any task name key is not a string, raise `TypeError`.

3. Every value in `tasks` must be a `list`.
   - If any prerequisite collection is not a list, raise `TypeError`.
   - A string value such as `"build"` is invalid even though strings are iterable.

4. Every prerequisite name inside each prerequisite list must be a `str`.
   - If any prerequisite name is not a string, raise `TypeError`.

5. A task may appear only as a prerequisite and not as a key in `tasks`.
   - Such a task must still be included in the output.
   - It is treated as having no prerequisites of its own.

6. Duplicate prerequisites for the same task are allowed.
   - Duplicates must be ignored.

7. If `tasks` is empty, return an empty list.

8. Each output batch must be sorted in lexicographic order.

9. The algorithm must be deterministic:
   - For the same input, it must always return the same batches in the same order.

10. If multiple tasks become ready at the same time, they must appear in the same batch.

11. If the dependency graph contains a cycle, raise `ValueError`.
    - A task depending on itself is considered a cycle.

12. The input dictionary and its prerequisite lists must not be mutated.
