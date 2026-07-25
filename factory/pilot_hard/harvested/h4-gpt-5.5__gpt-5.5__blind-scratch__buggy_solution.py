class WorkflowQueue:
    def __init__(self):
        self._tasks = {}
        self._dependents = {}
        self._next_order = 0

    @staticmethod
    def _is_plain_int(value):
        return type(value) is int

    @staticmethod
    def _validate_task_id(task_id):
        if not isinstance(task_id, str) or task_id == "":
            raise ValueError("task_id must be a non-empty string")

    @classmethod
    def _validate_plain_int(cls, value, name):
        if not cls._is_plain_int(value):
            raise TypeError(f"{name} must be a plain int")

    @classmethod
    def _validate_now_and_limit(cls, now, limit):
        cls._validate_plain_int(now, "now")
        if limit is not None:
            if not cls._is_plain_int(limit):
                raise TypeError("limit must be None or a non-negative plain int")
            if limit < 0:
                raise ValueError("limit must be non-negative")

    def _normalize_dependencies(self, task_id, depends_on):
        deps = []
        seen = set()

        try:
            iterator = iter(depends_on)
        except TypeError:
            raise TypeError("depends_on must be iterable")

        for dep in iterator:
            if not isinstance(dep, str) or dep == "":
                raise ValueError("dependency ids must be non-empty strings")
            if dep == task_id:
                raise ValueError("task may not depend on itself")
            if dep in self._tasks and self._tasks[dep]["state"] == "canceled":
                raise ValueError("task may not depend on a canceled task")
            if dep not in seen:
                seen.add(dep)
                deps.append(dep)

        return tuple(deps)

    def _would_create_cycle(self, task_id, deps):
        known_deps = [dep for dep in deps if dep in self._tasks]
        if not known_deps:
            return False

        stack = list(known_deps)
        seen = set()

        while stack:
            current = stack.pop()
            if current == task_id:
                return True
            if current in seen:
                continue
            seen.add(current)

            record = self._tasks.get(current)
            if record is None:
                continue

            for dep in record["deps"]:
                if dep in self._tasks:
                    stack.append(dep)

        return False

    def add(self, task_id, *, priority=0, available_at=0, depends_on=()):
        self._validate_task_id(task_id)

        if task_id in self._tasks:
            raise ValueError("duplicate task_id")

        self._validate_plain_int(priority, "priority")
        self._validate_plain_int(available_at, "available_at")

        deps = self._normalize_dependencies(task_id, depends_on)

        if self._would_create_cycle(task_id, deps):
            raise ValueError("dependency cycle")

        self._tasks[task_id] = {
            "state": "pending",
            "priority": priority,
            "available_at": available_at,
            "deps": deps,
            "order": self._next_order,
        }
        self._next_order += 1

        self._dependents.setdefault(task_id, set())
        for dep in deps:
            self._dependents.setdefault(dep, set()).add(task_id)

    def reschedule(self, task_id, *, priority=None, available_at=None):
        self._validate_task_id(task_id)

        if task_id not in self._tasks:
            raise KeyError(task_id)

        record = self._tasks[task_id]
        if record["state"] != "pending":
            raise ValueError("only pending tasks can be rescheduled")

        if priority is not None:
            self._validate_plain_int(priority, "priority")
        if available_at is not None:
            self._validate_plain_int(available_at, "available_at")

        if priority is not None:
            record["priority"] = priority
        if available_at is not None:
            record["available_at"] = available_at

    def _is_ready(self, task_id, now):
        record = self._tasks[task_id]

        if record["state"] != "pending":
            return False
        if record["available_at"] > now:
            return False

        for dep in record["deps"]:
            dep_record = self._tasks.get(dep)
            if dep_record is None or dep_record["state"] != "completed":
                return False

        return True

    def _ready_ids(self, now):
        ready = [
            task_id
            for task_id in self._tasks
            if self._is_ready(task_id, now)
        ]
        ready.sort(
            key=lambda tid: (
                -self._tasks[tid]["priority"],
                self._tasks[tid]["available_at"],
                self._tasks[tid]["order"],
            )
        )
        return ready

    def peek_ready(self, now, limit=None):
        self._validate_now_and_limit(now, limit)

        if limit == 0:
            return []

        ready = self._ready_ids(now)
        if limit is None:
            return ready
        return ready[:limit]

    def pop_ready(self, now, limit=None):
        self._validate_now_and_limit(now, limit)

        if limit == 0:
            return []

        ready = self._ready_ids(now)
        if limit is not None:
            ready = ready[:limit]

        for task_id in ready:
            self._tasks[task_id]["state"] = "running"

        return ready

    def complete(self, task_id):
        self._validate_task_id(task_id)

        if task_id not in self._tasks:
            raise KeyError(task_id)

        record = self._tasks[task_id]
        if record["state"] != "running":
            raise ValueError("only running tasks can be completed")

        record["state"] = "completed"

    def cancel(self, task_id):
        self._validate_task_id(task_id)

        if task_id not in self._tasks:
            raise KeyError(task_id)

        if self._tasks[task_id]["state"] in ("completed", "canceled"):
            raise ValueError("completed or canceled tasks cannot be canceled")

        to_cancel = {task_id}
        stack = [task_id]

        while stack:
            current = stack.pop()
            for dependent in self._dependents.get(current, ()):
                if dependent in to_cancel:
                    continue
                record = self._tasks.get(dependent)
                if record is None:
                    continue
                if record["state"] in ("pending", "running"):
                    to_cancel.add(dependent)
                    stack.append(dependent)

        ordered_others = sorted(
            (tid for tid in to_cancel if tid != task_id),
            key=lambda tid: self._tasks[tid]["order"],
        )
        result = [task_id] + ordered_others

        for tid in result:
            self._tasks[tid]["state"] = "canceled"

        return result

    def status(self, task_id):
        self._validate_task_id(task_id)

        if task_id not in self._tasks:
            return "unknown"
        return self._tasks[task_id]["state"]