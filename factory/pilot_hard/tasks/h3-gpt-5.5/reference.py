from dataclasses import dataclass
from typing import Any

__all__ = ["TaskScheduler"]


@dataclass
class _Task:
    task_id: str
    priority: int
    due: int
    payload: Any
    order: int


class TaskScheduler:
    def __init__(self) -> None:
        self._tasks: dict[str, _Task] = {}
        self._next_order = 0

    @staticmethod
    def _validate_task_id(task_id: str) -> None:
        if not isinstance(task_id, str) or task_id == "":
            raise ValueError("task_id must be a non-empty string")

    @staticmethod
    def _validate_int(name: str, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an int")

    @classmethod
    def _validate_nonnegative_int(cls, name: str, value: int) -> None:
        cls._validate_int(name, value)
        if value < 0:
            raise ValueError(f"{name} must be non-negative")

    @classmethod
    def _validate_limit(cls, limit: int | None) -> None:
        if limit is None:
            return
        cls._validate_nonnegative_int("limit", limit)

    def __len__(self) -> int:
        return len(self._tasks)

    def schedule(
        self,
        task_id: str,
        priority: int,
        due: int,
        payload: object = None,
    ) -> None:
        self._validate_task_id(task_id)
        self._validate_int("priority", priority)
        self._validate_int("due", due)

        existing = self._tasks.get(task_id)
        if existing is None:
            order = self._next_order
            self._next_order += 1
        else:
            order = existing.order

        self._tasks[task_id] = _Task(
            task_id=task_id,
            priority=priority,
            due=due,
            payload=payload,
            order=order,
        )

    def cancel(self, task_id: str) -> bool:
        self._validate_task_id(task_id)

        if task_id not in self._tasks:
            return False

        del self._tasks[task_id]
        return True

    def postpone(self, task_id: str, delay: int) -> bool:
        self._validate_task_id(task_id)
        self._validate_nonnegative_int("delay", delay)

        task = self._tasks.get(task_id)
        if task is None:
            return False

        task.due += delay
        return True

    def get(self, task_id: str) -> tuple[int, int, object] | None:
        self._validate_task_id(task_id)

        task = self._tasks.get(task_id)
        if task is None:
            return None

        return (task.priority, task.due, task.payload)

    def peek_ready(
        self,
        now: int,
        limit: int | None = None,
    ) -> list[tuple[str, object]]:
        selected = self._select_ready(now, limit)
        return self._as_result(selected)

    def pop_ready(
        self,
        now: int,
        limit: int | None = None,
    ) -> list[tuple[str, object]]:
        selected = self._select_ready(now, limit)
        result = self._as_result(selected)

        for task in selected:
            current = self._tasks.get(task.task_id)
            if current is task:
                del self._tasks[task.task_id]

        return result

    def _select_ready(self, now: int, limit: int | None) -> list[_Task]:
        self._validate_int("now", now)
        self._validate_limit(limit)

        ready = self._ready_tasks(now)
        ordered = self._order_tasks(ready)

        if limit is None:
            return ordered

        return ordered[:limit]

    def _ready_tasks(self, now: int) -> list[_Task]:
        ready: list[_Task] = []

        for task in self._tasks.values():
            if task.due <= now:
                ready.append(task)

        return ready

    @staticmethod
    def _order_tasks(tasks: list[_Task]) -> list[_Task]:
        return sorted(
            tasks,
            key=lambda task: (-task.priority, task.due, task.order),
        )

    @staticmethod
    def _as_result(tasks: list[_Task]) -> list[tuple[str, object]]:
        result: list[tuple[str, object]] = []

        for task in tasks:
            result.append((task.task_id, task.payload))

        return result
