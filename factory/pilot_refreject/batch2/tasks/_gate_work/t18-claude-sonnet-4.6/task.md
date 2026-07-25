# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` from left to right across `nums`. For each position, compute the median of the `k` elements currently in the window and append it to the result list.

The result list has length `len(nums) - k + 1`.

## Median Definition

- If `k` is **odd**, the median is the **middle element** of the sorted window.
- If `k` is **even**, the median is the **average of the two middle elements** of the sorted window (i.e., `(sorted[k//2 - 1] + sorted[k//2]) / 2`).
- The median is always returned as a `float`.

## Behavioral Requirements

1. **Normal case (odd k):** For a window of odd size `k`, return the single middle element of the sorted window as a float.
2. **Normal case (even k):** For a window of even size `k`, return the average of the two middle elements as a float.
3. **Window equals full array:** When `k == len(nums)`, the result list contains exactly one element — the median of the entire array.
4. **Window size 1:** When `k == 1`, every element is its own median; the result list equals `nums` with each element cast to float.
5. **Duplicate values:** Windows containing duplicate numbers must be handled correctly (duplicates appear multiple times in the sorted window).
6. **Negative numbers:** Windows may contain negative numbers; the median must be computed correctly.
7. **Floating-point inputs:** `nums` may contain floats, not just integers.
8. **Invalid `k` — too large:** If `k > len(nums)`, raise a `ValueError` with a message containing the text `"k"` and `"exceeds"`.
9. **Invalid `k` — zero or negative:** If `k <= 0`, raise a `ValueError` with a message containing the text `"k"` and `"positive"`.
10. **Empty `nums`:** If `nums` is empty and `k > 0`, raise a `ValueError` with a message containing the text `"k"` and `"exceeds"` (since `k > len(nums)` is `k > 0`).
11. **Single-element list:** When `nums` has exactly one element and `k == 1`, the result is a list containing that single element as a float.
12. **Result type:** Every element of the returned list must be a `float` (not `int`).

## Error Behavior

- Raise `ValueError` (not any other exception type) for all invalid inputs.
- The error message for `k <= 0` must contain both `"k"` and `"positive"`.
- The error message for `k > len(nums)` must contain both `"k"` and `"exceeds"`.
