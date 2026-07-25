# Task: Sliding Window Median

## Overview

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` from left to right across `nums` and compute the median of each window position. Return a list of medians in order.

The **median** is defined as:
- If `k` is **odd**: the middle element of the sorted window.
- If `k` is **even**: the **average** of the two middle elements of the sorted window.

## Parameters

- `nums`: A list of integers or floats (may contain duplicates, negatives, or zeros).
- `k`: A positive integer specifying the window size.

## Return Value

A list of floats (or ints) of length `len(nums) - k + 1`, where each element is the median of the corresponding window.

## Error Behavior

- If `nums` is empty, return an empty list `[]`.
- If `k` is less than 1, raise a `ValueError` with the message `"k must be at least 1"`.
- If `k` is greater than `len(nums)` (and `nums` is non-empty), raise a `ValueError` with the message `"k must not exceed the length of nums"`.

## Behavioral Requirements

1. **Basic odd window**: For `k=3` and `nums=[1,3,2,5,4]`, the result is `[2.0, 3.0, 4.0]`.
2. **Basic even window**: For `k=2` and `nums=[1,3,2,5,4]`, the result is `[2.0, 2.5, 3.5, 4.5]`.
3. **Window equals array length**: For `k=len(nums)`, return a single median of the entire array.
4. **Window size 1**: Every element is its own median; return a copy of `nums` as floats.
5. **Duplicate values**: Duplicates must be handled correctly (e.g., `nums=[2,2,2,2]`, `k=3` → `[2.0, 2.0]`).
6. **Negative numbers**: Windows containing negative values must produce correct medians.
7. **Even window with non-integer median**: The average of two middle elements may be a non-integer float.
8. **Empty input**: `sliding_window_median([], k)` returns `[]` for any positive `k` — do NOT raise an error; return `[]`.
9. **k < 1**: Raise `ValueError("k must be at least 1")`.
10. **k > len(nums)** (non-empty list): Raise `ValueError("k must not exceed the length of nums")`.
11. **Single-element list with k=1**: Returns `[nums[0]]` as a float.
12. **All negative values**: Correct medians computed for windows of all-negative numbers.
13. **Floating-point inputs**: Works correctly when `nums` contains floats.
