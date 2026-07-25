# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` across the list from left to right. For each position of the window, compute the median of the `k` elements currently in the window and append it to the result list.

The result list has length `len(nums) - k + 1`.

## Median Definition

- If `k` is **odd**, the median is the **middle element** of the sorted window.
- If `k` is **even**, the median is the **average of the two middle elements** of the sorted window.

## Behavioral Requirements

1. **Normal odd-k case**: For a window of odd size, return the exact middle element of the sorted window.
2. **Normal even-k case**: For a window of even size, return the average of the two middle elements. The result should be a float (e.g., `3.5`, not `3`).
3. **Window equals list length**: When `k == len(nums)`, the result list contains exactly one median value.
4. **Window size 1**: When `k == 1`, every element is its own window; the result equals the input list as floats.
5. **All identical elements**: When all elements in the list are the same, every window median equals that value.
6. **Negative numbers**: The function must handle negative numbers correctly.
7. **Floating-point inputs**: The function must handle float inputs correctly.
8. **Single element list with k=1**: The result is a list containing that single element as a float.
9. **Duplicate values across windows**: Windows with repeated values must produce correct medians.
10. **Even k with non-integer median**: The average of the two middle elements may be a non-integer float; it must be computed correctly.
11. **Invalid input — k <= 0**: Raise a `ValueError` with the message `"k must be a positive integer"`.
12. **Invalid input — k > len(nums)**: Raise a `ValueError` with the message `"k must not exceed the length of nums"`.
13. **Empty list with k=1**: Raise a `ValueError` with the message `"k must not exceed the length of nums"` (since `len([]) == 0 < k == 1`).
14. **Result values are always floats**: Every value in the returned list must be of type `float`.

## Return Type

`list[float]` — a list of median values, one per window position.

## Error Behavior

- If `k <= 0`: raise `ValueError("k must be a positive integer")`
- If `k > len(nums)`: raise `ValueError("k must not exceed the length of nums")`
- Note: an empty list with any `k >= 1` triggers the second error.
