from typing import Any as _Any

__all__ = ["TimedPriorityRetryQueue"]


class TimedPriorityRetryQueue:
    def __init__(self, max_attempts: int = 3) -> None:
        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        self._max_attempts = max_attempts
        self._jobs: dict[str, dict[str, _Any]] = {}
        self._dead: list[tuple[str, _Any, int]] = []
        self._next_order = 0

    def add(
        self,
        job_id: str,
        payload=None,
        *,
        priority: int = 0,
        available_at: int = 0,
    ) -> None:
        if job_id in self._jobs:
            raise ValueError(f"active job already exists: {job_id!r}")
        self._jobs[job_id] = {
            "payload": payload,
            "priority": priority,
            "available_at": available_at,
            "attempts": 0,
            "state": "queued",
            "order": self._new_order(),
        }

    def pop(self, now: int):
        selected_id = None
        selected_key = None

        for job_id, job in self._jobs.items():
            if job["state"] != "queued":
                continue
            if job["available_at"] > now:
                continue

            key = (-job["priority"], job["available_at"], job["order"])
            if selected_key is None or key < selected_key:
                selected_key = key
                selected_id = job_id

        if selected_id is None:
            return None

        job = self._jobs[selected_id]
        job["state"] = "in_flight"
        job["attempts"] += 1
        return selected_id, job["payload"], job["attempts"]

    def ack(self, job_id: str) -> bool:
        job = self._jobs.get(job_id)
        if job is None:
            return False
        if job["state"] != "in_flight":
            return False
        del self._jobs[job_id]
        return True

    def fail(
        self,
        job_id: str,
        now: int,
        *,
        delay: int = 0,
        priority_delta: int = 0,
    ) -> bool:
        if delay < 0:
            raise ValueError("delay must be non-negative")

        job = self._jobs.get(job_id)
        if job is None:
            return False
        if job["state"] != "in_flight":
            return False

        if job["attempts"] >= self._max_attempts:
            self._dead.append((job_id, job["payload"], job["attempts"]))
            del self._jobs[job_id]
            return True

        job["priority"] += priority_delta
        job["available_at"] = now + delay
        job["order"] = self._new_order()
        job["state"] = "queued"
        return True

    def reprioritize(self, job_id: str, priority: int) -> bool:
        job = self._jobs.get(job_id)
        if job is None:
            return False

        if job["state"] == "queued":
            job["priority"] = priority
            job["order"] = self._new_order()
            return True

        return False

    def cancel(self, job_id: str) -> bool:
        job = self._jobs.get(job_id)
        if job is None:
            return False

        if job["state"] in ("queued", "in_flight"):
            del self._jobs[job_id]
            return True

        return False

    def dead_letters(self) -> list[tuple[str, object, int]]:
        return list(self._dead)

    def __len__(self) -> int:
        return len(self._jobs)

    def _new_order(self) -> int:
        order = self._next_order
        self._next_order += 1
        return order
