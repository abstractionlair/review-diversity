# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` from left to right across `nums`. For each position, compute the **median** of the `k` elements currently in the window and append it to the result list.

The function returns a list of medians, one per window position. The number of windows is `len(nums) - k + 1`.

## Median Definition

- If `k` is **odd**, the median is the **middle element** of the sorted window.
- If `k` is **even**, the median is the **average of the two middle elements** of the sorted window (i.e., `(sorted[k//2 - 1] + sorted[k//2]) / 2`).

## Behavioral Requirements

1. **Normal case (odd k):** For `nums = [1, 3, -1, -3, 5, 3, 6, 7]` and `k = 3`, return `[1.0, -1.0, -1.0, 3.0, 5.0, 6.0]`.
2. **Normal case (even k):** For `nums = [1, 2, 3, 4]` and `k = 2`, return `[1.5, 2.5, 3.5]`.
3. **Window equals array length:** When `k == len(nums)`, return a list containing exactly one median (the median of the entire array).
4. **Window size 1:** When `k == 1`, every element is its own window; return a list of floats equal to each element.
5. **All identical elements:** When all elements are the same value `v`, every window median equals `float(v)`.
6. **Negative numbers:** The function must handle negative numbers correctly.
7. **Floating-point inputs:** The function must accept and correctly handle float values in `nums`.
8. **Even k with even-length array:** The two middle elements are averaged; result is a float (e.g., `[1, 2, 3, 4]`, `k=4` → `[2.5]`).
9. **Single element array with k=1:** Returns `[float(nums[0])]`.
10. **Invalid inputs — raise `ValueError`:**
    - If `k <= 0`, raise `ValueError`.
    - If `k > len(nums)`, raise `ValueError`.
    - If `nums` is empty, raise `ValueError`.
11. **Duplicate elements:** Duplicates are handled correctly; the sorted order determines median position.
12. **Result type:** All values in the returned list must be `float` (not `int`).

## Error Behavior

- Raise `ValueError` (with any message) when:
  - `nums` is an empty list.
  - `k <= 0`.
  - `k > len(nums)`.

## Examples

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# → [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]

sliding_window_median([1, 2, 3, 4], 2)
# → [1.5, 2.5, 3.5]

sliding_window_median([5], 1)
# → [5.0]

sliding_window_median([1, 2, 3, 4], 4)
# → [2.5]
```
