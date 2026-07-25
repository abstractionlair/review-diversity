# Task: `RetryQueue`

Implement a stateful retry/work queue in `solution.py`.

The queue stores uniquely identified jobs. Jobs may be pending, delayed until a virtual time, or leased to a worker. Workers reserve ready jobs, then either complete them or fail them back into the queue. Leases can also expire when virtual time advances.

## Required import surface

```python
from typing import Any, Dict, List, Optional, Tuple

class RetryQueue:
    def __init__(self, start: int = 0) -> None: ...

    def put(self, job_id: str, payload: Any = None, priority: int = 0, delay: int = 0) -> None: ...

    def reserve(self, worker: str, lease: int) -> Optional[Tuple[str, Any, int]]: ...

    def complete(self, job_id: str) -> bool: ...

    def fail(self, job_id: str, delay: int = 0, priority: Optional[int] = None) -> bool: ...

    def cancel(self, job_id: str) -> bool: ...

    def advance(self, seconds: int) -> List[str]: ...

    def peek_ready(self) -> Optional[str]: ...

    def ready_count(self) -> int: ...

    def status(self, job_id: str) -> Optional[Dict[str, Any]]: ...

    def __len__(self) -> int: ...

    def __contains__(self, job_id: object) -> bool: ...
```

## Virtual time

- The queue has an integer virtual clock.
- `RetryQueue(start=0)` starts the clock at `start`.
- `start` must be an integer greater than or equal to zero.
- `advance(seconds)` moves the clock forward by `seconds`.
- `seconds` must be an integer greater than or equal to zero.
- Time never moves backwards.

## Jobs

Each job has:

- `job_id`: unique string identifier.
- `payload`: arbitrary Python value.
- `priority`: integer. Lower numbers are reserved first.
- `attempts`: integer retry count. New jobs start at `0`.
- Pending availability time.
- Optional in-flight worker and lease expiration time.
- FIFO ordering metadata used to break ties.

A job is **ready** exactly when:

1. it is pending, not in-flight, and
2. its availability time is less than or equal to the current virtual time.

## Ordering

When choosing among ready jobs:

1. Lower `priority` wins.
2. Ties are broken by FIFO order.

FIFO order is reset whenever a job enters or re-enters the pending queue:

- new `put`;
- updating an existing pending job with `put`;
- `fail`;
- lease expiration.

This means a failed or lease-expired job goes behind older ready jobs of the same priority.

`peek_ready()` returns the `job_id` that `reserve()` would choose next, but does not reserve it.

## `put`

```python
put(job_id: str, payload: Any = None, priority: int = 0, delay: int = 0) -> None
```

Adds or updates a pending job.

- `priority` must be an integer.
- `delay` must be an integer greater than or equal to zero.
- The job's availability time becomes `current_time + delay`.
- If `job_id` does not already exist, create a new pending job with `attempts == 0`.
- If `job_id` exists and is pending, update its `payload`, `priority`, availability time, and FIFO order. Its `attempts` count is preserved.
- If `job_id` exists and is currently in-flight, raise `ValueError`.
- Before performing its main behavior, `put` must process any leases that are already expired at the current virtual time.

## `reserve`

```python
reserve(worker: str, lease: int) -> Optional[Tuple[str, Any, int]]
```

Reserves the next ready job for `worker`.

- `lease` must be an integer greater than zero.
- Before selecting a job, process expired leases.
- If no job is ready, return `None`.
- Otherwise mark the selected job as in-flight until `current_time + lease`.
- Return `(job_id, payload, attempts)`.

A reserved in-flight job is not visible to `peek_ready`, `ready_count`, or other `reserve` calls until it is completed, failed, canceled, or its lease expires.

## `complete`

```python
complete(job_id: str) -> bool
```

Completes an in-flight job.

- Before performing its main behavior, process expired leases.
- If `job_id` exists and is in-flight, remove it and return `True`.
- Otherwise return `False`.

Completing a pending job returns `False`.

## `fail`

```python
fail(job_id: str, delay: int = 0, priority: Optional[int] = None) -> bool
```

Moves an in-flight job back to pending.

- Before performing its main behavior, process expired leases.
- `delay` must be an integer greater than or equal to zero.
- If `priority` is not `None`, it must be an integer and becomes the job's new priority.
- If `priority` is `None`, the job keeps its old priority.
- If `job_id` exists and is in-flight:
  - increment its `attempts` by `1`;
  - clear worker and lease information;
  - set availability to `current_time + delay`;
  - reset FIFO order;
  - return `True`.
- If `job_id` is missing or pending, return `False`.

## Lease expiration

When a lease expires, the job automatically returns to pending.

A lease is expired when `lease_until <= current_time`.

When a job returns because of lease expiration:

- increment its `attempts` by `1`;
- clear worker and lease information;
- make it pending and available immediately at the current virtual time;
- reset FIFO order.

If multiple leases expire at the same time, process them deterministically by:

1. earlier `lease_until` first;
2. then older FIFO/reservation order.

`advance(seconds)` must process all leases expired after the clock move and return a list of expired `job_id`s in that deterministic processing order.

Other public methods also process leases that are already expired at the current time before doing their main work, but only `advance` returns the list.

## `cancel`

```python
cancel(job_id: str) -> bool
```

Removes a job whether pending or in-flight.

- Before performing its main behavior, process expired leases.
- If the job existed, remove it and return `True`.
- Otherwise return `False`.

## Counts and inspection

```python
ready_count() -> int
```

Returns the number of currently ready pending jobs.

```python
len(queue) -> int
```

Returns the number of active jobs, including pending, delayed, and in-flight jobs.

```python
job_id in queue
```

Returns whether the job currently exists.

```python
status(job_id) -> Optional[Dict[str, Any]]
```

Returns `None` if the job does not exist.

Otherwise returns a new dictionary with exactly these keys:

```python
{
    "job_id": job_id,
    "payload": payload,
    "priority": priority,
    "attempts": attempts,
    "state": "pending" or "in_flight",
    "available_at": availability_time_or_None,
    "worker": worker_or_None,
    "lease_until": lease_until_or_None,
}
```

For pending jobs, `worker` and `lease_until` are `None`.

For in-flight jobs, `available_at` is `None`.

Mutating the returned dictionary must not mutate queue state.
