# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of exactly `k` elements from left to right across `nums`. For each position, compute the **median** of the `k` elements currently in the window and append it to the result list.

The result list has length `len(nums) - k + 1`.

## Median Definition

- If the window has an **odd** number of elements, the median is the **middle element** when the elements are sorted.
- If the window has an **even** number of elements, the median is the **average of the two middle elements** when the elements are sorted.

## Behavioral Requirements

1. **Normal case**: For a list of length `n` and window size `k`, return a list of `n - k + 1` medians, one per window position.
2. **Window equals list length**: If `k == len(nums)`, return a single-element list containing the median of the entire list.
3. **Window of size 1**: If `k == 1`, every element is its own median; return a copy of `nums` as floats.
4. **Odd window size**: The median is the single middle element (as a float) of the sorted window.
5. **Even window size**: The median is the average (as a float) of the two middle elements of the sorted window.
6. **Duplicate values**: Duplicate values in the window must be handled correctly; they each occupy their own sorted position.
7. **Negative numbers**: The function must handle negative numbers correctly.
8. **Floating-point inputs**: The function must accept and correctly process float values in `nums`.
9. **Empty list**: If `nums` is empty, return an empty list `[]`.
10. **Invalid window size**: If `k <= 0`, raise a `ValueError` with the message `"k must be a positive integer"`.
11. **Window larger than list**: If `k > len(nums)` (and `nums` is non-empty), raise a `ValueError` with the message `"k must not exceed the length of nums"`.
12. **Single-element list with k=1**: Return `[float(nums[0])]`.
13. **Result values are always floats**: Every element of the returned list must be of type `float`.

## Examples

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# => [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]

sliding_window_median([1, 2, 3, 4], 2)
# => [1.5, 2.5, 3.5]

sliding_window_median([5], 1)
# => [5.0]
```
