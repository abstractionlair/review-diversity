# Task: weighted interval scheduling

Implement the following function in `solution.py`:

```python
def max_value_schedule(intervals: list[tuple[int, int, int]]) -> int:
    ...
```

Each interval is a tuple `(start, end, value)` of integers. An interval is valid only when `start < end`.

Choose a subset of intervals with no overlapping intervals, maximizing the sum of their `value`s. Return that maximum total value as an `int`.

## Overlap rule

Treat intervals as half-open ranges `[start, end)`:

- Two intervals overlap if they share any time strictly inside both ranges.
- If one interval has `end == start` of another interval, they do **not** overlap.
- Therefore, touching intervals are compatible and may both be selected.

## Empty selection and negative values

Selecting no intervals is allowed and has total value `0`.

This means:

- `[]` returns `0`.
- A single positive interval returns its value.
- Negative-value intervals should be skipped when they would reduce the total.
- If all intervals have negative value, the result is `0`.

## Invalid input

If any interval has `start >= end`, raise `ValueError`.

You do not need to perform additional type validation beyond normal Python tuple unpacking/comparison behavior.

## Required complexity

Your implementation must run in **O(n log n)** time or better for `n = len(intervals)`.

The intended approach is:

1. Sort intervals by end time.
2. Use dynamic programming over that sorted order.
3. For each interval, use binary search, such as `bisect_right`, to find the latest compatible earlier interval whose `end <= start`.

A linear scan for the compatible interval inside the DP loop is not sufficient because it is O(n²) on adversarial inputs.

## Edge cases covered by the tests

The tests exercise all of the following behavior:

- Empty input returns `0`.
- A single positive interval returns its value.
- All-negative intervals can all be skipped, returning `0`.
- When all intervals mutually overlap, only the best single interval is selectable.
- Intervals that exactly touch are compatible and can all be selected.
- Duplicate intervals are handled correctly: overlapping copies cannot both be selected, but either copy may be used.
- Input intervals may be unsorted and must be sorted internally.
- Negative intervals mixed with positive intervals are skipped when harmful.
- Non-greedy cases where the global optimum is not obtained by simply taking the largest or earliest interval.
- Invalid intervals with `start >= end` raise `ValueError`.

## Performance test

The performance test builds this deterministic adversarial input:

```python
n = 6000
intervals = [(0, i + 1, (i % 7) - 3) for i in range(n)]
```

All intervals overlap each other, and the correct answer is `3`.

The test asserts that `max_value_schedule(intervals)` returns `3` and completes in less than **0.75 seconds**. An O(n log n) DP with binary search should finish with substantial headroom; an O(n²) DP that linearly scans backward for each interval should exceed this budget while still terminating.
