# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` from left to right across `nums`. For each position of the window, compute the **median** of the `k` elements currently in the window, and collect these medians into a result list.

The result list has length `len(nums) - k + 1`.

## Median Definition

- If `k` is **odd**, the median is the **middle element** when the window's elements are sorted.
- If `k` is **even**, the median is the **average of the two middle elements** when the window's elements are sorted (i.e., the average of the elements at indices `k//2 - 1` and `k//2` in the sorted window).

## Behavioral Requirements

1. **Normal case (odd k):** For `nums = [1, 3, -1, -3, 5, 3, 6, 7]` and `k = 3`, return `[1.0, -1.0, -1.0, 3.0, 5.0, 6.0]`.
2. **Normal case (even k):** For `nums = [1, 2, 3, 4]` and `k = 2`, return `[1.5, 2.5, 3.5]`.
3. **Window equals array length:** When `k == len(nums)`, return a single-element list containing the median of the entire array.
4. **Window of size 1:** When `k == 1`, return a list equal to `nums` (each element is its own median), with each value as a `float`.
5. **Window of size 1 with negative numbers:** Negative numbers must be returned correctly as floats.
6. **Even k with duplicate values:** Duplicates must be handled correctly (e.g., `[1, 1, 1, 1]` with `k = 2` returns `[1.0, 1.0, 1.0]`).
7. **Odd k with duplicate values:** e.g., `[3, 3, 3, 3, 3]` with `k = 3` returns `[3.0, 3.0, 3.0]`.
8. **Single-element list:** `nums = [42]` with `k = 1` returns `[42.0]`.
9. **k larger than array length:** If `k > len(nums)`, raise a `ValueError`.
10. **k less than or equal to zero:** If `k <= 0`, raise a `ValueError`.
11. **Empty list:** If `nums` is empty and `k > 0`, raise a `ValueError`.  If `nums` is empty and `k <= 0`, raise a `ValueError`.
12. **Floating-point inputs:** The function must handle float inputs correctly (e.g., `[1.5, 2.5, 3.5]` with `k = 2` returns `[2.0, 3.0]`).
13. **All negative numbers:** e.g., `[-5, -3, -1, -2, -4]` with `k = 3` returns `[-3.0, -2.0, -2.0]`.
14. **Return type:** All returned values must be `float` (not `int`).

## Error Behavior

- Raise `ValueError` if `k <= 0`.
- Raise `ValueError` if `nums` is empty.
- Raise `ValueError` if `k > len(nums)`.

## Examples

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# → [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]

sliding_window_median([1, 2, 3, 4], 2)
# → [1.5, 2.5, 3.5]

sliding_window_median([5], 1)
# → [5.0]
```
