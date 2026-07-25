# Task: Dependency-aware workflow queue

Implement a module `solution.py` exporting a single class named `WorkflowQueue`.

`WorkflowQueue` is a small stateful scheduler for string task ids. Tasks can have priorities, earliest-available times, and dependencies on other tasks. Popping a task marks it as running; completing a running task can make dependent tasks ready.

## Class and method signatures

```python
class WorkflowQueue:
    def __init__(self):
        ...

    def add(self, task_id, *, priority=0, available_at=0, depends_on=()):
        ...

    def reschedule(self, task_id, *, priority=None, available_at=None):
        ...

    def peek_ready(self, now, limit=None):
        ...

    def pop_ready(self, now, limit=None):
        ...

    def complete(self, task_id):
        ...

    def cancel(self, task_id):
        ...

    def status(self, task_id):
        ...
```

## Task ids and states

Each task id must be a non-empty `str`.

A task has one of these states:

- `"pending"`: added but not popped, completed, or canceled
- `"running"`: returned by `pop_ready` but not completed or canceled
- `"completed"`: completed successfully
- `"canceled"`: canceled directly or by cascade
- `"unknown"`: returned only by `status()` for ids that have never been added

Task ids are unique forever. You may not add a task id again after it has been added, even if the old task was completed or canceled.

## `add(task_id, *, priority=0, available_at=0, depends_on=()) -> None`

Adds a new pending task.

- `task_id` must be a non-empty `str`; otherwise raise `ValueError`.
- Duplicate `task_id` raises `ValueError`.
- `priority` and `available_at` must be plain `int` values; otherwise raise `TypeError`.
- `depends_on` is an iterable of non-empty string task ids.
- Duplicate dependency ids are ignored, preserving their first occurrence.
- A task may depend on ids that have not been added yet. Such dependencies block readiness until a task with that id is added and completed.
- A task may depend on an already completed task.
- A task may not depend on itself; raise `ValueError`.
- A task may not depend on an already canceled task; raise `ValueError`.
- Adding a task that would create a dependency cycle among known tasks raises `ValueError` and must leave the queue unchanged.

## Readiness

A task is ready at time `now` if all of these are true:

1. Its state is `"pending"`.
2. `available_at <= now`.
3. Every dependency id exists in the queue.
4. Every dependency task is `"completed"`.

Unknown dependencies are blockers. Canceled dependencies also prevent readiness, though adding new dependencies on already canceled tasks is rejected.

## Ready ordering

Whenever ready tasks are returned, they must be ordered by:

1. Higher `priority` first.
2. For equal priority, lower `available_at` first.
3. For equal priority and available time, original insertion order first.

The original insertion order is assigned by the first successful `add()` call for a task and must never change. In particular, `reschedule()` must not change insertion order.

## `peek_ready(now, limit=None) -> list[str]`

Returns ready task ids at time `now` in ready ordering without changing task state.

- `now` must be a plain `int`; otherwise raise `TypeError`.
- `limit=None` returns all ready tasks.
- `limit` must be `None` or a non-negative plain `int`; otherwise raise `TypeError` or `ValueError` as appropriate.
- `limit=0` returns `[]`.

## `pop_ready(now, limit=None) -> list[str]`

Returns ready task ids using the same rules as `peek_ready`, then changes each returned task state from `"pending"` to `"running"`.

The `now` and `limit` validation rules are the same as `peek_ready`.

Running tasks are not returned by later `peek_ready()` or `pop_ready()` calls.

## `complete(task_id) -> None`

Marks a running task as completed.

- Unknown `task_id` raises `KeyError`.
- Completing a pending, completed, or canceled task raises `ValueError`.
- Completing a task may make dependent pending tasks ready.

## `reschedule(task_id, *, priority=None, available_at=None) -> None`

Updates a pending task's priority and/or earliest-available time.

- Unknown `task_id` raises `KeyError`.
- Rescheduling a running, completed, or canceled task raises `ValueError`.
- If `priority is not None`, it must be a plain `int`; otherwise raise `TypeError`.
- If `available_at is not None`, it must be a plain `int`; otherwise raise `TypeError`.
- Passing `None` for a field leaves that field unchanged.
- Rescheduling must not change original insertion order.

## `cancel(task_id) -> list[str]`

Cancels a pending or running task and every pending/running task that directly or indirectly depends on it.

- Unknown `task_id` raises `KeyError`.
- Canceling a completed or already canceled task raises `ValueError`.
- Completed tasks are never canceled by cascade.
- The returned list contains the directly canceled `task_id` first, followed by the other newly canceled task ids in original insertion order.

## `status(task_id) -> str`

Returns the task's state string, or `"unknown"` if the id has never been added.

- `task_id` must be a non-empty `str`; otherwise raise `ValueError`.
