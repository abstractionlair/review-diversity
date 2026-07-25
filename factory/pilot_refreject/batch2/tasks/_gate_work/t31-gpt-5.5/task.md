# Build Batch Planner

Implement a function that groups build targets into the minimum number of parallel build batches while respecting prerequisite relationships.

## Signature

```python
def plan_build_batches(dependencies: dict[str, set[str]]) -> list[list[str]]:
    ...
```

## Description

`dependencies` maps each build target name to the set of target names that must be built before it.

The function must return a list of batches. Each batch is a list of target names that can be built in parallel at that step. A target may appear in a batch only after all of its prerequisites appeared in earlier batches.

## Behavioral requirements

- Return type must be `list[list[str]]`.
- If `dependencies` is empty, return an empty list.
- Every key in `dependencies` is a build target.
- Every prerequisite name appearing in any dependency set is also a build target, even if it does not appear as a key in `dependencies`.
  - Such prerequisite-only targets have no prerequisites of their own.
- Each target must appear exactly once in the returned batches.
- The returned batches must be minimal:
  - At each step, include every not-yet-built target whose prerequisites have all already been built.
  - Do not unnecessarily delay a buildable target to a later batch.
- Names within each batch must be sorted in ascending lexicographic order using Python’s normal string ordering.
- The function must be deterministic regardless of dictionary insertion order or set iteration order.
- The input `dependencies` and its nested sets must not be mutated.
- If the dependency graph contains a cycle, including a self-cycle such as `{"a": {"a"}}`, raise `ValueError`.
  - The error message must contain the lowercase word `"cycle"`.

## Assumptions

- Inputs are expected to match the annotated type `dict[str, set[str]]`.
- No validation is required for values outside that type.
