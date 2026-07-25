# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` from left to right across `nums`. For each window position, compute the median of the `k` elements in that window and append it to the result list.

The result list has length `len(nums) - k + 1`.

## Median Definition

- If `k` is **odd**, the median is the middle element of the sorted window.
- If `k` is **even**, the median is the **average** of the two middle elements of the sorted window (i.e., the mean of the elements at indices `k//2 - 1` and `k//2` in the sorted window).

## Behavioral Requirements

1. **Normal case (odd k):** For a window of odd size `k`, return the single middle element of each sorted window.
2. **Normal case (even k):** For a window of even size `k`, return the average of the two middle sorted elements of each window.
3. **Window size 1:** When `k = 1`, every element is its own median; the result equals the input list (as floats).
4. **Window size equals list length:** When `k = len(nums)`, the result has exactly one element — the median of the entire list.
5. **All elements identical:** When all elements are the same value, every window median equals that value.
6. **Negative numbers:** The function must handle negative numbers correctly.
7. **Floating-point inputs:** The function must accept and correctly handle float values in `nums`.
8. **Empty list:** If `nums` is empty, return an empty list `[]`.
9. **Invalid window size:** If `k <= 0` or `k > len(nums)`, raise a `ValueError`.
10. **Duplicate values:** Windows containing duplicate values must be handled correctly (duplicates participate in sorting normally).
11. **Result type:** Each element of the returned list must be a `float` (not an `int`).

## Error Behavior

- Raise `ValueError` with any message if `k <= 0`.
- Raise `ValueError` with any message if `k > len(nums)` (and `nums` is non-empty).
- Return `[]` (empty list) if `nums` is empty (no error raised, regardless of `k`).

## Examples

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# → [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]

sliding_window_median([1, 2, 3, 4], 2)
# → [1.5, 2.5, 3.5]

sliding_window_median([5], 1)
# → [5.0]
```
