# Task: Stateful TaskScheduler

Implement a module `solution.py` that exports a class named `TaskScheduler`.

The scheduler stores active tasks keyed by a unique `task_id`. Each task has:

- `task_id`: a non-empty `str`
- `priority`: an `int`
- `due`: an `int` timestamp
- `payload`: any Python object, defaulting to `None`
- an internal insertion order assigned by the scheduler

The scheduler is stateful: scheduling, updating, postponing, cancelling, peeking, and popping all interact through the same active-task state.

## Required API

```python
class TaskScheduler:
    def __init__(self) -> None: ...

    def schedule(
        self,
        task_id: str,
        priority: int,
        due: int,
        payload: object = None,
    ) -> None: ...

    def cancel(self, task_id: str) -> bool: ...

    def postpone(self, task_id: str, delay: int) -> bool: ...

    def get(self, task_id: str) -> tuple[int, int, object] | None: ...

    def peek_ready(
        self,
        now: int,
        limit: int | None = None,
    ) -> list[tuple[str, object]]: ...

    def pop_ready(
        self,
        now: int,
        limit: int | None = None,
    ) -> list[tuple[str, object]]: ...

    def __len__(self) -> int: ...
```

## Behavior

### Active tasks

Only active tasks are stored. A task stops being active when it is cancelled or returned by `pop_ready`.

`len(scheduler)` returns the number of active tasks.

### `schedule(task_id, priority, due, payload=None)`

Adds or updates an active task.

If `task_id` is not currently active:

- create a new active task
- assign it the next internal insertion order

If `task_id` is already active:

- replace its `priority`, `due`, and `payload`
- keep its original insertion order
- do not increase the number of active tasks

If a task was previously cancelled or popped, scheduling the same `task_id` again creates a fresh task with a fresh insertion order.

### `cancel(task_id)`

Removes an active task.

Returns:

- `True` if an active task existed and was removed
- `False` if no active task with that id exists

### `postpone(task_id, delay)`

Adds `delay` to the task’s current `due` timestamp.

Returns:

- `True` if an active task existed and was postponed
- `False` if no active task with that id exists

Postponing does not change priority, payload, or insertion order.

A delay of `0` is allowed.

### `get(task_id)`

Returns the active task’s current data as:

```python
(priority, due, payload)
```

Returns `None` if no active task with that id exists.

### Ready tasks

A task is ready when:

```python
task.due <= now
```

`peek_ready(now, limit=None)` returns ready tasks without removing them.

`pop_ready(now, limit=None)` returns ready tasks and removes exactly the returned tasks from the scheduler.

Returned ready tasks are ordered by:

1. higher `priority` first
2. lower `due` timestamp first
3. earlier insertion order first

The returned value is always a list of:

```python
(task_id, payload)
```

### Limits

For `peek_ready` and `pop_ready`:

- `limit=None` means return all ready tasks
- `limit=0` means return an empty list and remove nothing
- a positive limit returns at most that many ready tasks

### Validation and errors

Validation happens before mutating scheduler state.

For all methods accepting `task_id`:

- `task_id` must be a `str`
- `task_id` must not be empty
- otherwise raise `ValueError`

For `priority`, `due`, and `now`:

- each must be an `int`
- `bool` is not accepted even though it is a subclass of `int`
- otherwise raise `TypeError`

For `delay`:

- must be an `int`
- `bool` is not accepted
- otherwise raise `TypeError`
- must be greater than or equal to `0`
- otherwise raise `ValueError`

For `limit`:

- may be `None`
- otherwise must be an `int`
- `bool` is not accepted
- otherwise raise `TypeError`
- must be greater than or equal to `0`
- otherwise raise `ValueError`
