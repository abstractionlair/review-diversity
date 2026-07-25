# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` from left to right across `nums`. For each position, compute the median of the `k` elements currently in the window and append it to the result list.

The function returns a list of medians, one per window position. The result list has length `len(nums) - k + 1`.

## Median Definition

- If `k` is **odd**, the median is the middle element of the sorted window.
- If `k` is **even**, the median is the **average of the two middle elements** of the sorted window (i.e., `(sorted[k//2 - 1] + sorted[k//2]) / 2`).

## Behavioral Requirements

1. **Normal case (odd k):** For `nums = [1, 3, -1, -3, 5, 3, 6, 7]` and `k = 3`, return `[1.0, -1.0, -1.0, 3.0, 5.0, 6.0]`.
2. **Normal case (even k):** For `nums = [1, 2, 3, 4]` and `k = 2`, return `[1.5, 2.5, 3.5]`.
3. **Window equals full array (odd length):** When `k == len(nums)` and the length is odd, return a single-element list with the median of the entire array.
4. **Window equals full array (even length):** When `k == len(nums)` and the length is even, return a single-element list with the average of the two middle elements.
5. **Window of size 1:** When `k == 1`, every element is its own window; return a list equal to `nums` (as floats).
6. **Empty input:** When `nums` is an empty list, return an empty list (regardless of `k`).
7. **Single-element list with k=1:** Return a list containing that single element as a float.
8. **Duplicate values:** Handle windows containing duplicate numbers correctly (e.g., `[2, 2, 2, 2]` with `k = 3` returns `[2.0, 2.0]`).
9. **Negative numbers:** Handle windows with negative numbers correctly.
10. **Floating-point inputs:** Accept and correctly handle float values in `nums`.
11. **k larger than the list:** If `k > len(nums)` and `nums` is non-empty, return an empty list.
12. **Result length:** The returned list always has exactly `max(0, len(nums) - k + 1)` elements.

## Error Behavior

- If `k <= 0`, raise a `ValueError` with the message `"k must be a positive integer"`.
- If `k` is not an integer, raise a `TypeError` with the message `"k must be an integer"`.

## Return Type

`list[float]` — all medians must be returned as Python `float` values.
