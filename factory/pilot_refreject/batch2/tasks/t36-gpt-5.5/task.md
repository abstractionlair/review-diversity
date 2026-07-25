# Task: Resolve a deterministic build order

Implement a function that computes a valid build order for targets with prerequisites.

## Signature

```python
from collections.abc import Iterable

def resolve_build_order(dependencies: dict[str, Iterable[str]]) -> list[str]:
    ...
```

## Description

`dependencies` maps each target name to an iterable of prerequisite target names. A target may only be built after all of its prerequisites have been built.

Return a list of target names in a valid build order. If more than one target is available to build at the same time, choose the lexicographically smallest target name first, using Python's normal string ordering. This rule applies repeatedly at every step, so the returned order must be the lexicographically smallest valid topological order.

## Behavioral requirements

- An empty dependency mapping must return an empty list.
- Target names and prerequisite names are strings.
- A target with no prerequisites may be built immediately.
- All keys in `dependencies` must appear in the returned list.
- Prerequisite names that appear only inside prerequisite iterables and not as keys in `dependencies` must still appear in the returned list.
- Every prerequisite must appear before any target that depends on it.
- Duplicate prerequisite names for the same target must be treated as a single prerequisite and must not cause duplicate output entries.
- Prerequisite values may be any iterable of strings, not only lists.
- If multiple targets are available at the same time, the lexicographically smallest available target must be chosen next.
- Each target name must appear at most once in the returned list.
- Cyclic dependency graphs are invalid. If a cycle exists, including a self-dependency such as `{"a": ["a"]}`, raise `ValueError`.
- Invalid input must raise `TypeError`:
  - `dependencies` is not a `dict`;
  - any key is not a string;
  - any prerequisite collection is not iterable;
  - any prerequisite collection is itself a `str` or `bytes` object;
  - any prerequisite name is not a string.
