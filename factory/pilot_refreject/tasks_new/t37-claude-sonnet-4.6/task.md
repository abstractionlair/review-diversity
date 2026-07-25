# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` across `nums` from left to right. For each position of the window, compute the median of the `k` elements in that window and append it to the result list.

The result list has length `len(nums) - k + 1`.

## Median Definition

- If the window has an **odd** number of elements, the median is the **middle element** when the elements are sorted.
- If the window has an **even** number of elements, the median is the **average of the two middle elements** when the elements are sorted.

## Behavioral Requirements

1. **Basic sliding**: For a list of length `n` and window size `k`, the result has exactly `n - k + 1` elements.
2. **Odd window size**: The median is the single middle element of the sorted window.
3. **Even window size**: The median is the arithmetic mean of the two central elements of the sorted window.
4. **Window equals list length**: When `k == len(nums)`, the result has exactly one element — the median of the entire list.
5. **Window size of 1**: When `k == 1`, every element is its own median, so the result equals `nums` (as floats).
6. **Duplicate values**: Windows containing duplicate values must be handled correctly; duplicates count separately.
7. **Negative numbers**: The function must handle negative numbers correctly.
8. **Floating-point inputs**: The function must accept and correctly process floating-point inputs.
9. **Empty list**: If `nums` is empty, return an empty list `[]`.
10. **Invalid window size**: If `k <= 0`, raise a `ValueError` with the message `"k must be a positive integer"`.
11. **Window larger than list**: If `k > len(nums)` and `nums` is non-empty, raise a `ValueError` with the message `"k must not exceed the length of nums"`.
12. **Single-element list with k=1**: Return a list containing that single element as a float.
13. **Result values are floats**: All values in the returned list must be of type `float`.

## Examples

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# => [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]

sliding_window_median([1, 2, 3, 4], 2)
# => [1.5, 2.5, 3.5]

sliding_window_median([1, 2, 3, 4], 4)
# => [2.5]

sliding_window_median([], 1)
# => []

sliding_window_median([5], 1)
# => [5.0]
```
