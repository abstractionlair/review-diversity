# Task: Sliding Window Median

## Overview

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` from left to right across `nums`. For each position, compute the **median** of the `k` elements currently in the window.

Return a list of medians, one per window position. The result list has length `len(nums) - k + 1`.

## Median Definition

- Sort the elements in the window.
- If `k` is **odd**, the median is the middle element (index `k // 2` in the sorted window).
- If `k` is **even**, the median is the **average** of the two middle elements (indices `k // 2 - 1` and `k // 2` in the sorted window), returned as a `float`.

## Behavioral Requirements

1. **Basic odd window**: For `k = 1`, every element is its own median; return a copy of `nums` as floats.
2. **Basic even window**: For `k = 2`, the median of each pair is their average.
3. **Window equals array length**: When `k == len(nums)`, return a single-element list containing the median of the entire array.
4. **Window larger than array**: If `k > len(nums)`, raise a `ValueError` with the message `"k must not exceed the length of nums"`.
5. **Empty list**: If `nums` is empty, raise a `ValueError` with the message `"nums must not be empty"`.
6. **k less than 1**: If `k < 1`, raise a `ValueError` with the message `"k must be at least 1"`.
7. **Duplicate values**: Duplicate values in the window must be handled correctly (they appear multiple times in the sorted window).
8. **Negative and floating-point numbers**: The function must handle negative numbers and non-integer floats.
9. **Even window average is float**: When `k` is even, the returned medians must be `float` values (not integer division).
10. **Odd window result type**: When `k` is odd, each median is the exact middle element (preserving its type — int stays int, float stays float).
11. **All identical elements**: A window of all identical values has a median equal to that value.
12. **Single element list with k=1**: Returns a list with that single element.

## Error Behavior

- Raise `ValueError` (not any other exception type) for all invalid inputs.
- Error checks must be performed in this order:
  1. `nums` is empty → `"nums must not be empty"`
  2. `k < 1` → `"k must be at least 1"`
  3. `k > len(nums)` → `"k must not exceed the length of nums"`

## Examples

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# → [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]   (odd k, middle element)

sliding_window_median([1, 2, 3, 4], 2)
# → [1.5, 2.5, 3.5]                     (even k, average of pair)

sliding_window_median([1, 2, 3, 4, 5], 5)
# → [3.0]                                (whole array)
```
