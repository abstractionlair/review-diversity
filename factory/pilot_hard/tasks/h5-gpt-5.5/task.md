# Task: deterministic delayed priority scheduler

Implement a module `solution.py` exporting a single public class, `JobScheduler`.

`JobScheduler` manages uniquely identified jobs. Each active job has:

- a string `job_id`
- an integer `priority`
- an integer `ready_at` time
- an arbitrary `payload`
- an internal FIFO sequence number used only for tie-breaking

The scheduler has a deterministic integer clock. It must never read the real system clock.

## Required API

```python
from typing import Any

class JobScheduler:
    def __init__(self, start_time: int = 0) -> None: ...

    @property
    def now(self) -> int: ...

    def add(
        self,
        job_id: str,
        priority: int = 0,
        delay: int = 0,
        payload: Any = None,
    ) -> bool: ...

    def advance(self, seconds: int) -> int: ...

    def reschedule(
        self,
        job_id: str,
        *,
        priority: int | None = None,
        delay: int | None = None,
        payload: Any = None,
        replace_payload: bool = False,
    ) -> bool: ...

    def cancel(self, job_id: str) -> bool: ...

    def peek_ready(self) -> tuple[str, Any] | None: ...

    def pop_ready(self) -> tuple[str, Any] | None: ...

    def pending(self) -> list[tuple[str, int, int, Any]]: ...
```

## Validation and errors

- `start_time`, `delay`, and `seconds` must be integers and must be non-negative.
  - Raise `TypeError` if one is not an `int`.
  - Raise `ValueError` if one is negative.
- `priority` must be an integer whenever a priority value is supplied.
  - Raise `TypeError` if it is not an `int`.
- `job_id` must be a non-empty string.
  - Raise `TypeError` if it is not a `str`.
  - Raise `ValueError` if it is `""`.
- `replace_payload` must be a `bool`.
  - Raise `TypeError` otherwise.
- Validation happens before checking whether a job exists. For example, `reschedule("missing", delay=-1)` raises `ValueError` rather than returning `False`.

## Clock behavior

- `now` returns the scheduler's current integer time.
- `advance(seconds)` increases the current time by `seconds` and returns the new time.
- Advancing by `0` is allowed and leaves the time unchanged.

## Adding jobs

`add(job_id, priority=0, delay=0, payload=None)` creates or replaces an active job.

- The job's `ready_at` time is `now + delay`.
- A job is ready when `ready_at <= now`.
- If `job_id` was not active, return `True`.
- If `job_id` was already active, replace its priority, delay/ready time, payload, and FIFO sequence number, then return `False`.
- Re-adding an existing active job gives it a new FIFO sequence number, so it becomes newer than jobs that were already active.

Canceled and popped jobs are no longer active. Adding their `job_id` again is treated as a new job and returns `True`.

## Rescheduling jobs

`reschedule(...)` updates an existing active job.

- If `job_id` is not active, return `False`.
- If `priority` is not `None`, replace the job's priority.
- If `delay` is not `None`, set the job's `ready_at` to `now + delay`.
- If `replace_payload` is `True`, replace the payload with the `payload` argument. This must allow setting the payload to `None`.
- If `replace_payload` is `False`, leave the existing payload unchanged.
- Every successful `reschedule` gives the job a new FIFO sequence number, even if no priority, delay, or payload value changes.
- Return `True` after successfully rescheduling an active job.

## Canceling jobs

`cancel(job_id)` removes an active job.

- Return `True` if a job was active and was removed.
- Return `False` if no active job had that id.
- Canceling a job prevents it from being returned by `peek_ready`, `pop_ready`, or `pending`.

## Ready job ordering

`peek_ready()` and `pop_ready()` consider only jobs whose `ready_at <= now`.

Among ready jobs, choose the job with:

1. higher `priority` first
2. if priorities tie, earlier `ready_at` first
3. if both tie, earlier FIFO sequence number first

Important edge case: a future high-priority job must not block a currently ready lower-priority job. Priority is compared only among jobs that are ready.

`peek_ready()` returns `(job_id, payload)` for the chosen ready job without removing it, or `None` if no jobs are ready.

`pop_ready()` returns `(job_id, payload)` for the chosen ready job and removes it, or `None` if no jobs are ready.

## Pending snapshot

`pending()` returns a list of active jobs as tuples:

```python
(job_id, priority, ready_at, payload)
```

The returned list is ordered as follows:

1. All currently ready jobs first, in the exact order they would be popped at the current time.
2. Then all future jobs, ordered by:
   - earlier `ready_at` first
   - then higher `priority`
   - then earlier FIFO sequence number

Calling `pending()` must not mutate scheduler state.
