# Task: timed priority retry queue

Implement a Python module `solution.py` exporting the class `TimedPriorityRetryQueue`.

This is a stateful queue for jobs that may be scheduled for the future, popped for processing, acknowledged, retried, reprioritized, canceled, and eventually dead-lettered.

## Required API

```python
class TimedPriorityRetryQueue:
    def __init__(self, max_attempts: int = 3) -> None: ...

    def add(
        self,
        job_id: str,
        payload=None,
        *,
        priority: int = 0,
        available_at: int = 0,
    ) -> None: ...

    def pop(self, now: int):
        ...

    def ack(self, job_id: str) -> bool:
        ...

    def fail(
        self,
        job_id: str,
        now: int,
        *,
        delay: int = 0,
        priority_delta: int = 0,
    ) -> bool:
        ...

    def reprioritize(self, job_id: str, priority: int) -> bool:
        ...

    def cancel(self, job_id: str) -> bool:
        ...

    def dead_letters(self) -> list[tuple[str, object, int]]:
        ...

    def __len__(self) -> int:
        ...
```

Only `TimedPriorityRetryQueue` needs to be exported.

## Concepts

A job is either:

- **queued**: waiting to be popped,
- **in flight**: already popped and waiting for `ack`, `fail`, or `cancel`,
- **finished**: acknowledged, canceled, or moved to dead letters.

`len(queue)` returns the number of active jobs, meaning queued plus in-flight jobs. Dead-lettered, acknowledged, and canceled jobs are not counted.

## Constructor

```python
TimedPriorityRetryQueue(max_attempts: int = 3)
```

- `max_attempts` is the maximum number of times a job may be popped for processing.
- If `max_attempts < 1`, raise `ValueError`.
- A job is dead-lettered when it fails after having already been popped `max_attempts` times.

## `add`

```python
add(job_id: str, payload=None, *, priority: int = 0, available_at: int = 0) -> None
```

Adds a new queued job.

- `job_id` must be unique among active jobs.
- If `job_id` is already queued or in flight, raise `ValueError`.
- A `job_id` may be reused after the previous job with that id has been acknowledged, canceled, or dead-lettered.
- `payload` is stored and later returned by `pop`.
- `priority` is an integer. Higher priority jobs are selected before lower priority jobs.
- `available_at` is an integer timestamp. A job may be popped only when `available_at <= now`.
- Each successful `add` receives an internal increasing insertion order used for tie-breaking.

## `pop`

```python
pop(now: int) -> tuple[str, object, int] | None
```

Pops one queued job that is ready at timestamp `now`.

A job is ready if:

```python
job.available_at <= now
```

Among ready queued jobs, choose in this exact order:

1. higher `priority` first,
2. lower `available_at` first,
3. lower current insertion/requeue order first.

Important edge case: a high-priority job scheduled for the future must not block a lower-priority job that is already ready.

When a job is popped:

- it becomes in flight,
- its attempt count is incremented,
- return `(job_id, payload, attempt_count)`,
- the first pop of a job returns attempt count `1`.

If no queued job is ready, return `None`.

In-flight jobs are not visible to `pop` again until they are failed and requeued.

## `ack`

```python
ack(job_id: str) -> bool
```

Acknowledges a successfully processed in-flight job.

- If `job_id` is currently in flight, remove it and return `True`.
- If `job_id` is queued, finished, or unknown, do not change the queue and return `False`.

## `fail`

```python
fail(job_id: str, now: int, *, delay: int = 0, priority_delta: int = 0) -> bool
```

Marks an in-flight job as failed.

- If `delay < 0`, raise `ValueError`.
- If `job_id` is not currently in flight, return `False`.
- If the job's current attempt count is greater than or equal to `max_attempts`, remove the job from active state, append it to dead letters, and return `True`.
- A dead-letter entry is a tuple `(job_id, payload, attempts)` where `attempts` is the final attempt count.
- Otherwise, requeue the job:
  - set `available_at` to `now + delay`,
  - set `priority` to its current priority plus `priority_delta`,
  - give it a fresh insertion/requeue order after all previously assigned orders,
  - make it queued again,
  - return `True`.

## `reprioritize`

```python
reprioritize(job_id: str, priority: int) -> bool
```

Changes the priority of an active job.

- If `job_id` is queued:
  - set its priority to `priority`,
  - keep its `available_at` unchanged,
  - give it a fresh insertion/requeue order after all previously assigned orders,
  - return `True`.
- If `job_id` is in flight:
  - set its stored priority to `priority`,
  - return `True`,
  - if it later fails and is requeued, the requeued priority starts from this stored priority before applying `priority_delta`.
- If `job_id` is finished or unknown, return `False`.

Reprioritizing a queued job to the same priority still refreshes its tie-breaking order.

## `cancel`

```python
cancel(job_id: str) -> bool
```

Cancels an active job.

- If `job_id` is queued or in flight, remove it from active state and return `True`.
- If `job_id` is finished or unknown, return `False`.
- Canceling an in-flight job means later `ack` or `fail` for that job returns `False`.

## `dead_letters`

```python
dead_letters() -> list[tuple[str, object, int]]
```

Returns a new list containing all dead-letter entries in the order jobs were dead-lettered.

Mutating the returned list must not mutate the queue's internal dead-letter list.

## Tested edge cases

The tests exercise all of the following behaviors:

- invalid `max_attempts`;
- empty queue pop behavior;
- duplicate active job ids for both queued and in-flight jobs;
- reusing a job id after cancellation;
- priority ordering, availability ordering, and insertion-order tie-breaking;
- future high-priority jobs not blocking ready lower-priority jobs;
- reprioritizing queued jobs, including reprioritizing to the same priority;
- retry delay and retry attempt counts;
- `priority_delta` during retry;
- dead-lettering exactly after the configured maximum attempt count;
- `dead_letters()` returning a defensive copy;
- `ack` only affecting in-flight jobs;
- `cancel` working for queued and in-flight jobs;
- in-flight jobs not being popped again until failed;
- reprioritizing an in-flight job and then failing it so the new priority affects its retry ordering.
