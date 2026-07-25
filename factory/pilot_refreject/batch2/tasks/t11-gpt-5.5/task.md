# Task: deterministic build order

Implement a function that computes a deterministic build order for items with prerequisites.

## Signature

```python
def build_order(dependencies: dict[str, list[str]]) -> list[str]:
    ...
```

## Description

`dependencies` maps an item name to a list of item names that must be completed before that item can be completed.

Return a list containing every item exactly once, in an order where every prerequisite appears before any item that depends on it.

Some prerequisites may appear only inside prerequisite lists and not as keys in the dictionary. These prerequisite-only items must still be included in the returned build order and should be treated as having no prerequisites of their own.

## Behavioral requirements

- The returned list must contain every unique item name that appears either:
  - as a key in `dependencies`, or
  - inside any prerequisite list.
- Every prerequisite must appear before the item that depends on it.
- If more than one item is currently buildable, choose the lexicographically smallest item name first.
  - This rule applies repeatedly throughout the build process, not just to the initial items.
- An empty dictionary must return an empty list.
- Duplicate prerequisite names in a single prerequisite list must be treated as one dependency.
- The function must not mutate the input dictionary or any of its prerequisite lists.
- If the dependency graph contains a cycle, raise `ValueError` with the message `"cycle detected"`.
  - A self-dependency such as `{"a": ["a"]}` is also a cycle.
- Invalid input must raise `TypeError`:
  - `dependencies` must be a `dict`.
  - Every key must be a `str`.
  - Every value must be a `list`.
  - Every item inside each prerequisite list must be a `str`.

Use only the Python standard library.
