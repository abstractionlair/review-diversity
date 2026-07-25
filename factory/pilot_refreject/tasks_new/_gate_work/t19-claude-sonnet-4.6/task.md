# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, return a list of medians, one for each window position. The first window covers `nums[0:k]`, the second covers `nums[1:k+1]`, and so on.

The **median** of a sorted sequence is defined as:
- If the sequence has an **odd** number of elements: the middle element.
- If the sequence has an **even** number of elements: the **average** of the two middle elements.

## Behavioral Requirements

1. **Normal case**: For a list of length `n` and window size `k`, the result has exactly `n - k + 1` elements.
2. **Odd window size**: The median is the single middle element of the sorted window.
3. **Even window size**: The median is the average of the two middle elements of the sorted window.
4. **Window equals list length**: When `k == len(nums)`, the result has exactly one element — the median of the entire list.
5. **Window size of 1**: Every element is its own window; the result equals the input list (as floats).
6. **Duplicate values**: Windows containing duplicate numbers must be handled correctly; duplicates are treated as distinct elements for ordering purposes but their values are equal.
7. **Negative numbers**: The function must handle negative numbers correctly.
8. **Floating-point inputs**: The function must accept and correctly process float values in `nums`.
9. **Empty list**: If `nums` is empty, return an empty list `[]`.
10. **Invalid window size**: If `k <= 0` or `k > len(nums)` (and `nums` is non-empty), raise a `ValueError` with a descriptive message.
11. **Single-element list with k=1**: Return a list containing that single element as a float.
12. **Monotonically increasing / decreasing inputs**: Must produce correct medians (no assumption of sorted input).

## Return Type

A `list[float]`. All returned medians must be of type `float` (or a numeric type that compares equal to the expected float).

## Error Behavior

- Raise `ValueError` if `k <= 0`.
- Raise `ValueError` if `nums` is non-empty and `k > len(nums)`.
- Return `[]` (empty list) for an empty `nums` regardless of `k`.
