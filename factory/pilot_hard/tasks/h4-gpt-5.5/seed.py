class WorkflowQueue:
    def __init__(self):
        self._tasks = {}
        self._next_order = 0

    def add(self, task_id, *, priority=0, available_at=0, depends_on=()):
        self._validate_task_id(task_id)
        if task_id in self._tasks:
            raise ValueError("duplicate task id")
        self._validate_int(priority, "priority")
        self._validate_int(available_at, "available_at")
        deps = self._clean_dependencies(depends_on)
        if task_id in deps:
            raise ValueError("task cannot depend on itself")
        for dep in deps:
            record = self._tasks.get(dep)
            if record is not None and record["state"] == "canceled":
                raise ValueError("dependency is canceled")
        graph = {}
        for existing_id, record in self._tasks.items():
            graph[existing_id] = list(record["deps"])
        graph[task_id] = list(deps)
        if self._has_cycle_from(task_id, graph):
            raise ValueError("dependency cycle")
        self._tasks[task_id] = {
            "priority": priority,
            "available_at": available_at,
            "deps": deps,
            "state": "pending",
            "order": self._next_order,
        }
        self._next_order += 1

    def reschedule(self, task_id, *, priority=None, available_at=None):
        record = self._require_known(task_id)
        if record["state"] != "pending":
            raise ValueError("only pending tasks can be rescheduled")
        if priority is not None:
            self._validate_int(priority, "priority")
            record["priority"] = priority
        if available_at is not None:
            self._validate_int(available_at, "available_at")
            record["available_at"] = available_at
        record["order"] = self._next_order
        self._next_order += 1

    def peek_ready(self, now, limit=None):
        self._validate_int(now, "now")
        count = self._normalize_limit(limit)
        ready = self._ready_ids(now)
        if count is None:
            return ready
        return ready[:count]

    def pop_ready(self, now, limit=None):
        self._validate_int(now, "now")
        count = self._normalize_limit(limit)
        ready = self._ready_ids(now)
        if count is not None:
            ready = ready[:count]
        for task_id in ready:
            self._tasks[task_id]["state"] = "running"
        return ready

    def complete(self, task_id):
        record = self._require_known(task_id)
        if record["state"] != "running":
            raise ValueError("only running tasks can be completed")
        record["state"] = "completed"

    def cancel(self, task_id):
        record = self._require_known(task_id)
        if record["state"] not in ("pending", "running"):
            raise ValueError("only pending or running tasks can be canceled")
        affected = {task_id}
        changed = True
        while changed:
            changed = False
            for other_id, other in self._tasks.items():
                if other_id in affected:
                    continue
                if other["state"] not in ("pending", "running"):
                    continue
                for dep in other["deps"]:
                    if dep in affected:
                        affected.add(other_id)
                        changed = True
                        break
        rest = [item for item in affected if item != task_id]
        rest.sort(key=lambda item: self._tasks[item]["order"])
        ordered = [task_id] + rest
        for item in ordered:
            self._tasks[item]["state"] = "canceled"
        return ordered

    def status(self, task_id):
        self._validate_task_id(task_id)
        record = self._tasks.get(task_id)
        if record is None:
            return "unknown"
        return record["state"]

    def _ready_ids(self, now):
        ready = []
        for task_id, record in self._tasks.items():
            if self._is_ready_record(record, now):
                ready.append(task_id)
        ready.sort(key=self._sort_key)
        return ready

    def _is_ready_record(self, record, now):
        if record["state"] != "pending":
            return False
        if record["available_at"] > now:
            return False
        for dep in record["deps"]:
            dep_record = self._tasks.get(dep)
            if dep_record is None:
                return False
            if dep_record["state"] != "completed":
                return False
        return True

    def _sort_key(self, task_id):
        record = self._tasks[task_id]
        return (-record["priority"], record["available_at"], record["order"])

    def _require_known(self, task_id):
        self._validate_task_id(task_id)
        try:
            return self._tasks[task_id]
        except KeyError:
            raise KeyError(task_id)

    def _validate_task_id(self, task_id):
        if not isinstance(task_id, str) or task_id == "":
            raise ValueError("task id must be a non-empty string")

    def _validate_int(self, value, name):
        if type(value) is not int:
            raise TypeError(name + " must be an int")

    def _normalize_limit(self, limit):
        if limit is None:
            return None
        self._validate_int(limit, "limit")
        if limit < 0:
            raise ValueError("limit must be non-negative")
        return limit

    def _clean_dependencies(self, depends_on):
        result = []
        seen = set()
        try:
            iterator = iter(depends_on)
        except TypeError:
            raise TypeError("depends_on must be iterable")
        for dep in iterator:
            if not isinstance(dep, str) or dep == "":
                raise ValueError("dependency ids must be non-empty strings")
            if dep not in seen:
                seen.add(dep)
                result.append(dep)
        return tuple(result)

    def _has_cycle_from(self, start, graph):
        visiting = set()
        visited = set()

        def visit(node):
            if node in visiting:
                return True
            if node in visited:
                return False
            visiting.add(node)
            for dep in graph.get(node, ()):
                if dep in graph and visit(dep):
                    return True
            visiting.remove(node)
            visited.add(node)
            return False

        return visit(start)
