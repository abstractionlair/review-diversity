# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of exactly `k` elements across `nums` from left to right. For each position of the window, compute the median of the elements currently in the window and append it to the result list.

The result list has length `len(nums) - k + 1`.

## Median Definition

- If the window has an **odd** number of elements, the median is the **middle element** when the elements are sorted.
- If the window has an **even** number of elements, the median is the **average of the two middle elements** when the elements are sorted.

## Behavioral Requirements

1. **Basic operation**: For a window of size `k`, return a list of medians for each window position. The result has exactly `len(nums) - k + 1` elements.
2. **Odd window size**: The median is the single middle element of the sorted window.
3. **Even window size**: The median is the arithmetic mean of the two middle elements of the sorted window.
4. **Window equals array length**: When `k == len(nums)`, the result has exactly one element — the median of the entire array.
5. **Window of size 1**: When `k == 1`, every element is its own median; the result equals a copy of `nums` as floats.
6. **Empty input**: When `nums` is empty, return an empty list `[]`.
7. **Duplicate values**: Windows containing duplicate numbers must be handled correctly (duplicates count separately).
8. **Negative and floating-point numbers**: The function must handle negative numbers and floats correctly.
9. **Invalid window size**: If `k <= 0` or `k > len(nums)` (and `nums` is non-empty), raise a `ValueError`.
10. **Floating-point median**: The returned values must be `float` (or int-valued float). When the even-window median is a whole number, it may be returned as a float (e.g., `2.0`).

## Return Type

`list[float]` — a list of median values, one per window position.

## Error Behavior

- Raise `ValueError` if `k <= 0`.
- Raise `ValueError` if `nums` is non-empty and `k > len(nums)`.
- Return `[]` if `nums` is empty (no error raised, regardless of `k`).
