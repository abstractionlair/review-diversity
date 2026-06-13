# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, return a list of medians — one for each position where a complete window of size `k` fits. The first window is `nums[0:k]`, the second is `nums[1:k+1]`, and so on.

The **median** of a window is defined as:
- If `k` is **odd**: the middle element when the window is sorted.
- If `k` is **even**: the average of the two middle elements when the window is sorted.

## Behavioral Requirements

1. **Normal case (odd k):** For a window of odd length, return the single middle element of the sorted window.
2. **Normal case (even k):** For a window of even length, return the average of the two middle elements of the sorted window.
3. **Window equals list length:** When `k == len(nums)`, return a single-element list containing the median of the entire list.
4. **Window of size 1:** When `k == 1`, every element is its own median; return a copy of `nums` as floats.
5. **Empty list:** When `nums` is empty, return an empty list `[]`.
6. **Single-element list with k=1:** Return a list containing that single element as a float.
7. **Duplicate values:** Windows containing repeated values must be handled correctly (the sorted order still applies).
8. **Negative numbers:** Windows containing negative numbers must be handled correctly.
9. **Floating-point inputs:** The function must accept and correctly process float values in `nums`.
10. **k larger than list length:** When `k > len(nums)`, return an empty list `[]`.
11. **k equals zero:** When `k == 0`, raise a `ValueError` with the message `"k must be a positive integer"`.
12. **k is negative:** When `k < 0`, raise a `ValueError` with the message `"k must be a positive integer"`.
13. **Result length:** The returned list must have exactly `max(0, len(nums) - k + 1)` elements (when `k >= 1`).
14. **Return type:** All values in the returned list must be `float`.

## Error Behavior

- Raise `ValueError("k must be a positive integer")` if `k <= 0`.

## Examples

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# => [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]

sliding_window_median([1, 2, 3, 4], 2)
# => [1.5, 2.5, 3.5]

sliding_window_median([], 3)
# => []

sliding_window_median([5], 1)
# => [5.0]
```
