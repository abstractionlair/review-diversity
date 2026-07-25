from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

__all__ = ["RetryQueue"]


@dataclass
class _Job:
    job_id: str
    payload: Any
    priority: int
    attempts: int
    state: str
    available_at: Optional[int]
    worker: Optional[str]
    lease_until: Optional[int]
    order: int


class RetryQueue:
    def __init__(self, start: int = 0) -> None:
        if not isinstance(start, int) or start < 0:
            raise ValueError("start must be a non-negative integer")
        self._now = start
        self._jobs: Dict[str, _Job] = {}
        self._next_order_value = 0

    def _validate_int(self, name: str, value: int, minimum: Optional[int] = None) -> None:
        if not isinstance(value, int):
            raise ValueError(f"{name} must be an integer")
        if minimum is not None and value < minimum:
            raise ValueError(f"{name} must be at least {minimum}")

    def _next_order(self) -> int:
        value = self._next_order_value
        self._next_order_value += 1
        return value

    def _expire_due(self) -> List[str]:
        due: List[_Job] = []
        for job in self._jobs.values():
            if job.state == "in_flight" and job.lease_until is not None:
                if job.lease_until <= self._now:
                    due.append(job)

        due.sort(key=lambda job: (job.lease_until, job.order))

        expired_ids: List[str] = []
        for job in due:
            if job.job_id not in self._jobs:
                continue
            current = self._jobs[job.job_id]
            if current.state != "in_flight":
                continue
            if current.lease_until is None or current.lease_until > self._now:
                continue
            current.attempts += 1
            current.state = "pending"
            current.available_at = self._now
            current.worker = None
            current.lease_until = None
            current.order = self._next_order()
            expired_ids.append(current.job_id)
        return expired_ids

    def _ready_jobs(self) -> List[_Job]:
        ready: List[_Job] = []
        for job in self._jobs.values():
            if job.state == "pending" and job.available_at is not None:
                if job.available_at <= self._now:
                    ready.append(job)
        ready.sort(key=lambda job: (job.priority, job.order))
        return ready

    def put(self, job_id: str, payload: Any = None, priority: int = 0, delay: int = 0) -> None:
        self._expire_due()
        self._validate_int("priority", priority)
        self._validate_int("delay", delay, 0)

        available_at = self._now + delay
        existing = self._jobs.get(job_id)

        if existing is None:
            self._jobs[job_id] = _Job(
                job_id=job_id,
                payload=payload,
                priority=priority,
                attempts=0,
                state="pending",
                available_at=available_at,
                worker=None,
                lease_until=None,
                order=self._next_order(),
            )
            return

        if existing.state == "in_flight":
            raise ValueError("cannot put an in-flight job")

        existing.payload = payload
        existing.priority = priority
        existing.available_at = available_at
        existing.worker = None
        existing.lease_until = None
        existing.state = "pending"
        existing.order = self._next_order()

    def reserve(self, worker: str, lease: int) -> Optional[Tuple[str, Any, int]]:
        self._expire_due()
        self._validate_int("lease", lease, 1)

        ready = self._ready_jobs()
        if not ready:
            return None

        job = ready[0]
        job.state = "in_flight"
        job.worker = worker
        job.lease_until = self._now + lease
        job.available_at = None
        return (job.job_id, job.payload, job.attempts)

    def complete(self, job_id: str) -> bool:
        self._expire_due()
        job = self._jobs.get(job_id)
        if job is None:
            return False
        if job.state != "in_flight":
            return False
        del self._jobs[job_id]
        return True

    def fail(self, job_id: str, delay: int = 0, priority: Optional[int] = None) -> bool:
        self._expire_due()
        self._validate_int("delay", delay, 0)
        if priority is not None:
            self._validate_int("priority", priority)

        job = self._jobs.get(job_id)
        if job is None:
            return False
        if job.state != "in_flight":
            return False

        job.attempts += 1
        if priority is not None:
            job.priority = priority
        job.state = "pending"
        job.available_at = self._now + delay
        job.worker = None
        job.lease_until = None
        job.order = self._next_order()
        return True

    def cancel(self, job_id: str) -> bool:
        self._expire_due()
        if job_id not in self._jobs:
            return False
        del self._jobs[job_id]
        return True

    def advance(self, seconds: int) -> List[str]:
        self._validate_int("seconds", seconds, 0)
        self._now += seconds
        return self._expire_due()

    def peek_ready(self) -> Optional[str]:
        self._expire_due()
        ready = self._ready_jobs()
        if not ready:
            return None
        return ready[0].job_id

    def ready_count(self) -> int:
        self._expire_due()
        return len(self._ready_jobs())

    def status(self, job_id: str) -> Optional[Dict[str, Any]]:
        self._expire_due()
        job = self._jobs.get(job_id)
        if job is None:
            return None
        return {
            "job_id": job.job_id,
            "payload": job.payload,
            "priority": job.priority,
            "attempts": job.attempts,
            "state": job.state,
            "available_at": job.available_at,
            "worker": job.worker,
            "lease_until": job.lease_until,
        }

    def __len__(self) -> int:
        self._expire_due()
        return len(self._jobs)

    def __contains__(self, job_id: object) -> bool:
        self._expire_due()
        return job_id in self._jobs
