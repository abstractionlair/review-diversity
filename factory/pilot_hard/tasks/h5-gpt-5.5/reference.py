from typing import Any

__all__ = ["JobScheduler"]


class _Job:
    __slots__ = ("job_id", "priority", "ready_at", "payload", "seq")

    def __init__(
        self,
        job_id: str,
        priority: int,
        ready_at: int,
        payload: Any,
        seq: int,
    ) -> None:
        self.job_id = job_id
        self.priority = priority
        self.ready_at = ready_at
        self.payload = payload
        self.seq = seq

    def ready_tuple(self) -> tuple[int, int, int]:
        return (-self.priority, self.ready_at, self.seq)

    def future_tuple(self) -> tuple[int, int, int]:
        return (self.ready_at, -self.priority, self.seq)

    def snapshot(self) -> tuple[str, int, int, Any]:
        return (self.job_id, self.priority, self.ready_at, self.payload)


class JobScheduler:
    def __init__(self, start_time: int = 0) -> None:
        self._check_nonnegative_int(start_time, "start_time")
        self._now = start_time
        self._jobs: dict[str, _Job] = {}
        self._next_seq = 0

    @property
    def now(self) -> int:
        return self._now

    def add(
        self,
        job_id: str,
        priority: int = 0,
        delay: int = 0,
        payload: Any = None,
    ) -> bool:
        self._check_job_id(job_id)
        self._check_int(priority, "priority")
        self._check_nonnegative_int(delay, "delay")

        is_new = job_id not in self._jobs
        ready_at = self._now + delay
        seq = self._take_seq()
        self._jobs[job_id] = _Job(job_id, priority, ready_at, payload, seq)
        return is_new

    def advance(self, seconds: int) -> int:
        self._check_nonnegative_int(seconds, "seconds")
        self._now += seconds
        return self._now

    def reschedule(
        self,
        job_id: str,
        *,
        priority: int | None = None,
        delay: int | None = None,
        payload: Any = None,
        replace_payload: bool = False,
    ) -> bool:
        self._check_job_id(job_id)
        if priority is not None:
            self._check_int(priority, "priority")
        if delay is not None:
            self._check_nonnegative_int(delay, "delay")
        self._check_bool(replace_payload, "replace_payload")

        job = self._jobs.get(job_id)
        if job is None:
            return False

        if priority is not None:
            job.priority = priority
        if delay is not None:
            job.ready_at = self._now + delay
        if replace_payload:
            job.payload = payload
        job.seq = self._take_seq()
        return True

    def cancel(self, job_id: str) -> bool:
        self._check_job_id(job_id)
        if job_id in self._jobs:
            del self._jobs[job_id]
            return True
        return False

    def peek_ready(self) -> tuple[str, Any] | None:
        job = self._best_ready_job()
        if job is None:
            return None
        return (job.job_id, job.payload)

    def pop_ready(self) -> tuple[str, Any] | None:
        job = self._best_ready_job()
        if job is None:
            return None
        result = (job.job_id, job.payload)
        del self._jobs[job.job_id]
        return result

    def pending(self) -> list[tuple[str, int, int, Any]]:
        ready: list[_Job] = []
        future: list[_Job] = []

        for job in self._jobs.values():
            if job.ready_at <= self._now:
                ready.append(job)
            else:
                future.append(job)

        ready.sort(key=lambda job: job.ready_tuple())
        future.sort(key=lambda job: job.future_tuple())

        ordered = ready + future
        return [job.snapshot() for job in ordered]

    def _best_ready_job(self) -> _Job | None:
        best_job: _Job | None = None
        best_key: tuple[int, int, int] | None = None

        for job in self._jobs.values():
            if job.ready_at > self._now:
                continue

            key = job.ready_tuple()
            if best_key is None or key < best_key:
                best_key = key
                best_job = job

        return best_job

    def _take_seq(self) -> int:
        seq = self._next_seq
        self._next_seq += 1
        return seq

    @staticmethod
    def _check_int(value: Any, name: str) -> None:
        if type(value) is not int:
            raise TypeError(f"{name} must be an int")

    @classmethod
    def _check_nonnegative_int(cls, value: Any, name: str) -> None:
        cls._check_int(value, name)
        if value < 0:
            raise ValueError(f"{name} must be non-negative")

    @staticmethod
    def _check_job_id(job_id: Any) -> None:
        if type(job_id) is not str:
            raise TypeError("job_id must be a str")
        if job_id == "":
            raise ValueError("job_id must be non-empty")

    @staticmethod
    def _check_bool(value: Any, name: str) -> None:
        if type(value) is not bool:
            raise TypeError(f"{name} must be a bool")
