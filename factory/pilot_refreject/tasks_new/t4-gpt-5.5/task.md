# Task: Find the longest balanced span

Implement the following function in Python:

```python
def longest_balanced_span(events: list[str]) -> tuple[int, int] | None:
    ...
```

The function receives a list of event labels. Each event must be exactly one of the two strings `"A"` or `"B"`.

A contiguous span of the list is **balanced** if it contains the same number of `"A"` events and `"B"` events.

Return the longest non-empty balanced span as a pair of zero-based half-open indices:

```python
(start, end)
```

where `start` is inclusive and `end` is exclusive.

For example, if the best span covers `events[1]`, `events[2]`, and `events[3]`, return `(1, 4)`.

## Behavioral requirements

- The input is expected to be a `list[str]`.
- Every element of `events` must be exactly `"A"` or `"B"`.
  - The check is case-sensitive.
  - Any other value, including `"a"`, `"b"`, or `"C"`, is invalid.
  - If any invalid element is present, raise `ValueError`.
- A balanced span must be contiguous.
- A balanced span must be non-empty.
- Return indices using half-open interval semantics: `(start, end)` includes `start` and excludes `end`.
- If the entire input list is balanced, return `(0, len(events))`.
- A valid longest span may start at index `0`.
- A valid longest span may end at index `len(events)`.
- If more than one balanced span has the same maximum length, return the one with the smallest `start` index.
- If `events` is empty, return `None`.
- If there is no non-empty balanced span, return `None`.
- The function must not modify the input list.
