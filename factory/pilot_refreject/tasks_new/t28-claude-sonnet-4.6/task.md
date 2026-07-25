# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the list `nums`.

## Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a positive integer `k`, return a list of medians — one for each window of `k` consecutive elements as the window slides from left to right across `nums`.

The median of a window is defined as:
- If `k` is **odd**: the middle element when the window is sorted.
- If `k` is **even**: the **average of the two middle elements** when the window is sorted (as a float).

## Behavioral Requirements

1. **Normal case**: For a list of length `n` and window size `k`, the output list has exactly `n - k + 1` elements.
2. **Odd window size**: The median is the single middle element (index `k // 2` in the sorted window).
3. **Even window size**: The median is `(sorted_window[k//2 - 1] + sorted_window[k//2]) / 2.0`.
4. **Window equals list length**: When `k == len(nums)`, return a single-element list containing the median of the entire list.
5. **Window size of 1**: Every element is its own median; return a copy of `nums` as floats.
6. **Duplicate values**: Windows containing repeated values must be handled correctly.
7. **Negative numbers**: The function must handle negative numbers correctly.
8. **Floating-point inputs**: The function must accept and correctly process float values in `nums`.
9. **Invalid input — `k` less than 1**: Raise a `ValueError` with the message `"k must be at least 1"`.
10. **Invalid input — `k` greater than `len(nums)`**: Raise a `ValueError` with the message `"k must not exceed the length of nums"`.
11. **Empty list**: If `nums` is empty and `k` is 1, raise a `ValueError` with the message `"k must not exceed the length of nums"`. More generally, an empty `nums` with any `k >= 1` raises this error (since `k > len(nums) == 0`).
12. **Single-element list**: When `nums` has one element and `k == 1`, return `[float(nums[0])]`.
13. **All identical elements**: A window of identical values has a median equal to that value.

## Error Behavior

- Raise `ValueError("k must be at least 1")` if `k < 1`.
- Raise `ValueError("k must not exceed the length of nums")` if `k > len(nums)`.

Note: The check for `k < 1` should happen before the check for `k > len(nums)`.

## Return Type

Returns a `list[float]`.

## Example

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# => [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]

sliding_window_median([1, 2, 3, 4], 2)
# => [1.5, 2.5, 3.5]
```
