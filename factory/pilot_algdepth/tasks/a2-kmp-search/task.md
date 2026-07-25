# Task: Find all occurrences of a pattern in text

Implement the following function in `solution.py`:

```python
def find_all_occurrences(text: str, pattern: str) -> list[int]:
    ...
```

Return a list of all starting indices, using 0-based indexing, where `pattern` occurs in `text`.

## Required behavior

- Return all matches in ascending order.
- Include overlapping matches.
  - Example: `find_all_occurrences("aaaa", "aa")` must return `[0, 1, 2]`.
- If `pattern` is longer than `text`, return `[]`.
- If `pattern` equals `text` exactly, return `[0]`.
- If `pattern` is not present, return `[]`.
- If `text` is empty and `pattern` is non-empty, return `[]`.
- Unicode strings must be handled according to normal Python string indexing.
- Validate argument types before any other validation:
  - If `text` is not a `str`, raise `TypeError`.
  - If `pattern` is not a `str`, raise `TypeError`.
- An empty pattern is invalid:
  - If `pattern == ""`, raise `ValueError`.

## Complexity requirement

The implementation must run in **O(n + m)** time, where:

- `n = len(text)`
- `m = len(pattern)`

A Knuth-Morris-Pratt-style failure-function/prefix-table algorithm satisfies this requirement.

Do not use an algorithm that compares the pattern from scratch at every possible text position, because that is O(n * m) in the worst case.

## Performance requirement exercised by the tests

The test suite includes an adversarial worst-case input for repeated-from-scratch scanning:

```python
text = "a" * 20000 + "b"
pattern = "a" * 10000 + "b"
```

The correct result is:

```python
[10000]
```

Your implementation must return that result in less than **1.5 seconds** on the test environment.
