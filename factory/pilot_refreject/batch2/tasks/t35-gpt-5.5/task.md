# Task: Deterministic build order resolver

Implement the following function in Python:

```python
def resolve_build_order(dependencies: dict[str, list[str]]) -> list[str]:
    ...
```

The function computes an order in which named tasks can be built or executed, given their prerequisites.

Each key in `dependencies` is a task name. The corresponding value is a list of prerequisite task names that must appear earlier in the returned order.

For example:

```python
resolve_build_order({"app": ["lib"], "lib": ["core"], "core": []})
```

must return:

```python
["core", "lib", "app"]
```

## Behavioral requirements

- Return a `list[str]` containing every task exactly once.
- A task may appear only as a prerequisite and not as a key in `dependencies`; such tasks must still be included in the result.
- For every task, all of its prerequisites must appear before it in the returned list.
- If more than one task is available to build at the same time, choose the lexicographically smallest task name first. This tie-breaking rule applies repeatedly throughout the algorithm, not only to the initially available tasks.
- Duplicate prerequisite names in a task's prerequisite list must be treated as a single prerequisite.
  - For example, `{"app": ["lib", "lib"]}` should behave the same as `{"app": ["lib"]}`.
- An empty dependency mapping must return an empty list.
- The input dictionary and its contained prerequisite lists must not be mutated.
- If the dependency graph contains a cycle, raise `ValueError`.
  - A self-dependency such as `{"a": ["a"]}` is also a cycle and must raise `ValueError`.
- Invalid inputs must raise `TypeError`:
  - `dependencies` must be a `dict`.
  - Every task name key must be a `str`.
  - Every prerequisite list must be a `list`.
  - Every prerequisite name inside those lists must be a `str`.
