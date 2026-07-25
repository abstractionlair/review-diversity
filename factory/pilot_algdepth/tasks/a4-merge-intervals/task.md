# Task: merge touching or overlapping intervals

Implement one function in `solution.py`:

```python
def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    ...
```

## Behavior

Given a list of closed integer intervals `(start, end)`, return a new list of merged intervals.

Intervals may be provided in any order. The result must be sorted by ascending `start`.

Two intervals must be merged if they overlap **or touch at an endpoint**. Because intervals are closed, touching means the previous interval's `end` is exactly equal to the next interval's `start`.

For example:

```python
merge_intervals([(1, 5), (5, 9)]) == [(1, 9)]
```

Each returned interval must be a tuple `(start, end)`.

## Required edge-case behavior

The implementation must handle:

- Empty input: `[] -> []`
- A single interval
- Intervals given out of order
- Intervals that only touch at an endpoint
- Fully nested intervals, such as `(1, 10)` containing `(3, 4)`
- Duplicate intervals
- Single-point intervals where `start == end`
- Single-point intervals that touch a range, such as `(3, 3)` and `(1, 3)`
- Single-point intervals that are disjoint from nearby ranges
- Negative coordinates
- Chains where one interval bridges two previously separate clusters

## Input validity

Inputs are assumed to be well-formed:

- `intervals` is a list of 2-tuples
- each `start` and `end` is an `int`
- each interval satisfies `start <= end`

You do not need to validate malformed inputs. Behavior for malformed inputs is unspecified and will not be tested.

The function does not need to preserve the identity or order of the input list.

## Complexity requirement

The implementation must run in **O(n log n)** time or better for `n = len(intervals)`.

The intended approach is:

1. Sort intervals by start coordinate.
2. Perform one linear left-to-right merge pass.

The test suite includes a wall-clock performance test with approximately this input:

```python
n = 8000
intervals = [(2 * i, 2 * i + 1) for i in range(n)][::-1]
```

These intervals are all disjoint and deliberately provided in reverse order. The function must return them sorted by start and finish in under **1.5 seconds** on the test runner.
