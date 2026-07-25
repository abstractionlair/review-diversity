# Task: Interval Merge and Query

## Overview

Implement a class `IntervalSet` that maintains a collection of integer intervals and supports merging overlapping/adjacent intervals, as well as point and interval containment queries.

## Class Signature

```python
class IntervalSet:
    def __init__(self):
        ...

    def add(self, lo: int, hi: int) -> None:
        ...

    def intervals(self) -> list[tuple[int, int]]:
        ...

    def contains_point(self, x: int) -> bool:
        ...

    def contains_interval(self, lo: int, hi: int) -> bool:
        ...

    def total_length(self) -> int:
        ...
```

## Description

An `IntervalSet` stores a set of closed integer intervals `[lo, hi]` (where `lo <= hi`). Internally it always maintains a **canonical** representation: a sorted list of **non-overlapping, non-adjacent** intervals.

### `add(lo, hi)`

Adds the closed interval `[lo, hi]` to the set. After the operation the internal representation must remain canonical (sorted, non-overlapping, non-adjacent).

Two intervals are considered **adjacent** if one ends exactly one before the other begins (e.g., `[1, 3]` and `[4, 6]` are adjacent and must be merged into `[1, 6]`).

Two intervals **overlap** if they share at least one point.

### `intervals()`

Returns a list of `(lo, hi)` tuples representing the current canonical intervals, sorted in ascending order by `lo`.

### `contains_point(x)`

Returns `True` if the integer `x` is covered by any interval in the set, `False` otherwise.

### `contains_interval(lo, hi)`

Returns `True` if the entire closed interval `[lo, hi]` is covered by a single interval in the set, `False` otherwise. A single stored interval must cover `[lo, hi]` completely.

### `total_length()`

Returns the total number of integers covered by all intervals. For a single interval `[lo, hi]` this is `hi - lo + 1`.

## Behavioral Requirements

1. A freshly constructed `IntervalSet` has no intervals: `intervals()` returns `[]`, `total_length()` returns `0`.
2. Adding a single interval `[lo, hi]` results in exactly one interval.
3. Adding the same interval twice results in exactly one interval (idempotent).
4. Two **overlapping** intervals are merged into their union. E.g., adding `[1, 5]` then `[3, 8]` yields `[(1, 8)]`.
5. Two **adjacent** intervals (gap of exactly 1) are merged. E.g., adding `[1, 3]` then `[4, 6]` yields `[(1, 6)]`.
6. Two intervals with a gap of 2 or more are **not** merged. E.g., `[1, 3]` and `[5, 7]` remain separate: `[(1, 3), (5, 7)]`.
7. A new interval that spans multiple existing intervals merges all of them into one.
8. Intervals are always returned sorted by their lower bound.
9. `contains_point(x)` returns `True` if and only if `x` falls within at least one stored interval.
10. `contains_interval(lo, hi)` returns `True` if and only if there exists a **single** stored interval `[a, b]` such that `a <= lo` and `hi <= b`. It does NOT return `True` when the query interval is covered by multiple stored intervals combined.
11. `total_length()` returns the sum of `(hi - lo + 1)` for each stored interval.
12. `add(lo, hi)` raises `ValueError` if `lo > hi`.
13. `contains_interval(lo, hi)` raises `ValueError` if `lo > hi`.
14. Adding an interval that is completely contained within an existing interval leaves the set unchanged.
15. A single-point interval `[x, x]` is valid and has length 1.
