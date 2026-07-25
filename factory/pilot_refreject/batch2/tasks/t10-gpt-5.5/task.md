# Task: Compute dependency processing batches

Implement a function named `dependency_batches` that groups items into deterministic processing batches based on prerequisite relationships.

## Signature

```python
def dependency_batches(dependencies: dict[str, list[str] | set[str] | tuple[str, ...]]) -> list[list[str]]:
    ...
```

## Description

The input `dependencies` maps an item name to the collection of item names that must be processed before that item can be processed.

Return a list of batches. Each batch is a list of item names that can be processed at the same time, because all of their prerequisites have already appeared in earlier batches.

## Behavioral requirements

1. If `dependencies` is empty, return an empty list.
2. Every item that appears as a key in `dependencies` must appear exactly once in the returned batches.
3. Every item that appears only as a prerequisite value, and not as a key, must also appear exactly once in the returned batches. Such items are treated as having no prerequisites of their own.
4. An item may appear in a batch only if all of its prerequisites appeared in earlier batches, never in the same batch.
5. Each batch must contain all currently processable remaining items, not just one item.
6. Items inside each batch must be sorted lexicographically for deterministic output.
7. Duplicate prerequisite names for the same item must be ignored.
8. Independent items with no prerequisites must all appear in the first batch, sorted lexicographically.
9. If the dependency graph contains any cycle, including a self-dependency, raise `ValueError`.
10. The `ValueError` message for a cycle must contain the word `"cycle"` case-insensitively.
11. The function may assume the input is of the documented type. It does not need to validate non-string item names or non-iterable prerequisite collections.
