# Task: Build deterministic dependency batches

Implement the following function in Python:

```python
def build_order_batches(dependencies: dict[str, list[str]]) -> list[list[str]]:
    ...
```

The function receives a dependency graph describing items that must be built or processed. Each dictionary key is an item name, and its value is a list of item names that must be completed before that key item can be completed.

Return a list of batches. Each inner batch is a list of item names that can be completed at the same time. All prerequisites of an item must appear in earlier batches, never in the same batch.

## Behavioral requirements

1. `dependencies` must be a `dict`.
   - If it is not a `dict`, raise `TypeError`.

2. Every key in `dependencies` must be a `str`.
   - If any key is not a `str`, raise `TypeError`.

3. Every value in `dependencies` must be a `list`.
   - If any value is not a `list`, raise `TypeError`.

4. Every prerequisite name inside each value list must be a `str`.
   - If any prerequisite is not a `str`, raise `TypeError`.

5. An empty dictionary must return an empty list: `[]`.

6. Items with no prerequisites may appear in the first batch.

7. If multiple items are available in the same batch, that batch must be sorted lexicographically.

8. The returned batches themselves must be deterministic:
   - At each step, include all currently available items in one sorted batch.
   - Then remove those items and continue.

9. Prerequisite names that appear in value lists but are not keys in `dependencies` are still valid items.
   - Treat them as items with no prerequisites.

10. Duplicate prerequisite names in a value list must be ignored for dependency-counting purposes.
    - For example, `{"app": ["lib", "lib"]}` means `app` depends on `lib` once.

11. If the dependency graph contains a cycle, raise `ValueError`.
    - This includes direct self-dependencies such as `{"a": ["a"]}`.
    - This also includes longer cycles such as `{"a": ["b"], "b": ["a"]}`.

12. The function must not mutate the input dictionary or any of its prerequisite lists.
