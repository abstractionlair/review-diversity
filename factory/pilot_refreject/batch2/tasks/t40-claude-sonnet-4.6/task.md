# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` across `nums` from left to right and compute the median of each window position. Return a list of medians, one per window position.

The median is defined as:
- If `k` is **odd**: the middle element of the sorted window.
- If `k` is **even**: the **average** of the two middle elements of the sorted window.

## Behavioral Requirements

1. **Normal case**: For a list of length `n` and window size `k`, the result has exactly `n - k + 1` elements.
2. **Odd window size**: The median is the single middle element (index `k // 2` of the sorted window).
3. **Even window size**: The median is the arithmetic mean of the two middle elements (indices `k//2 - 1` and `k//2` of the sorted window), returned as a float.
4. **Window size 1**: Every element is its own median; the result is a copy of `nums` as floats.
5. **Window size equals list length**: The result has exactly one element — the median of the entire list.
6. **Duplicate values**: Duplicates are handled correctly (they appear multiple times in the sorted window).
7. **Negative numbers**: Negative values are handled correctly.
8. **Floating-point inputs**: The function accepts and correctly processes float values.
9. **Invalid window size `k <= 0`**: Raise a `ValueError` with the message `"k must be a positive integer"`.
10. **Invalid window size `k > len(nums)`**: Raise a `ValueError` with the message `"k must not exceed the length of nums"`.
11. **Empty list with `k = 1`**: Raise a `ValueError` with the message `"k must not exceed the length of nums"` (since `k=1 > len([])=0`).
12. **Single-element list with `k = 1`**: Returns `[element]` as a float.
13. **All identical elements**: The median equals that repeated value.
14. **Result values are always floats**: Every element in the returned list must be of type `float`.

## Error Behavior

- Raise `ValueError("k must be a positive integer")` if `k <= 0`.
- Raise `ValueError("k must not exceed the length of nums")` if `k > len(nums)`.

## Examples

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# → [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]

sliding_window_median([1, 2, 3, 4], 2)
# → [1.5, 2.5, 3.5]

sliding_window_median([5], 1)
# → [5.0]
```
