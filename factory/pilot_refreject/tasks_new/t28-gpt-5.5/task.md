# Task: Find the earliest common meeting slot

Implement the following function in Python:

```python
def earliest_common_slot(
    calendars: list[list[tuple[int, int]]],
    duration: int
) -> tuple[int, int] | None:
    ...
```

The function receives free-time calendars for zero or more participants and returns the earliest time interval during a single day when all participants are free for at least `duration` minutes.

Times are represented as integer minute offsets from the start of the day. Valid times are from `0` through `1440`, where `0` is midnight at the start of the day and `1440` is midnight at the end of the day.

Each free-time interval is half-open: `(start, end)` means the participant is free from `start` inclusive up to, but not including, `end`.

## Behavioral requirements

- `duration` must be an integer from `1` through `1440`, inclusive.
  - If `duration` is not an integer, or is outside this range, raise `ValueError`.
- Each interval must contain exactly two integer values: `(start, end)`.
  - Each interval must satisfy `0 <= start < end <= 1440`.
  - If any interval is malformed or violates these bounds, raise `ValueError`.
- The input calendars may be unsorted.
- Intervals within a single participant's calendar may overlap.
  - Overlapping intervals for the same participant must be treated as one continuous free period.
- Intervals within a single participant's calendar may touch exactly, such as `(10, 20)` and `(20, 30)`.
  - Touching intervals for the same participant must be treated as one continuous free period.
- The returned meeting slot must be half-open and have exactly the requested length: `(start, start + duration)`.
- If multiple valid meeting slots exist, return the one with the earliest start time.
- If no participant calendars are provided, treat the whole day as free and return `(0, duration)`.
- If any participant has no free intervals, there is no common slot and the function must return `None`.
- If all participants share some free time but no common free interval is long enough for `duration`, return `None`.
- Adjacent intervals from different participants do not overlap. For example, one participant free during `(0, 60)` and another free during `(60, 120)` have no common free minute.
- A slot ending exactly at `1440` is valid.
- The function must not mutate the input calendars or their interval ordering.
