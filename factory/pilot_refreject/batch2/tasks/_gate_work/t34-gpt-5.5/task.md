# Task: Compress Integer Ranges

Implement a function named `compress_ranges` in Python.

## Function signature

```python
def compress_ranges(numbers: Iterable[int]) -> str:
    ...
```

## Return type

Returns a `str`.

## Description

Given an iterable of integers, return a compact comma-separated string describing the unique integers in ascending order.

The function must:

1. Remove duplicate integers.
2. Sort the remaining integers in ascending numeric order.
3. Group maximal consecutive runs of integers.
4. Format each group according to its length:
   - A run of length 1 is formatted as the single integer, for example `"7"`.
   - A run of length 2 is formatted as two separate integers, for example `"7,8"`.
   - A run of length 3 or more is formatted as `"start-end"`, for example `"7-10"`.
5. Join all formatted parts with commas and no spaces.

## Behavioral requirements

- Empty input must return the empty string `""`.
- A single integer must be returned as that integer's decimal string.
- Runs of exactly two consecutive integers must not be compressed into range notation.
- Runs of three or more consecutive integers must be compressed into `"start-end"` notation.
- Input may be unsorted; output must always be sorted ascending.
- Duplicate integers must be ignored.
- Negative integers must be supported using Python's normal decimal formatting. For example, the run `[-3, -2, -1]` must be formatted as `"-3--1"`.
- The input may be any iterable, including one-pass iterators such as generators.
- If `numbers` is not iterable, raise `TypeError`.
- If any item yielded by `numbers` is not exactly of type `int`, raise `TypeError`.
- Boolean values must be rejected with `TypeError`, even though `bool` is a subclass of `int`.
- Do not silently coerce strings, floats, or other types to integers.
