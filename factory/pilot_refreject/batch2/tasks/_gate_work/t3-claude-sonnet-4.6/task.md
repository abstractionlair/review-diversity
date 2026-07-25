# Task: Sliding Window Median

## Overview

Implement a function `sliding_window_median` that computes the median of every contiguous subarray (window) of a given size `k` over an input list of numbers.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

### Parameters
- `nums`: A list of integers or floats.
- `k`: A positive integer specifying the window size.

### Return Type
Returns a `list[float]` containing the median of each window of size `k`, in order from left to right.

## Definition of Median
- For a window of size `k`, sort the elements of the window.
- If `k` is **odd**, the median is the middle element (index `k // 2` of the sorted window).
- If `k` is **even**, the median is the **average** of the two middle elements (indices `k // 2 - 1` and `k // 2` of the sorted window).

## Behavioral Requirements

1. **Normal case**: For a list of length `n` and window size `k`, the result has exactly `n - k + 1` elements.
2. **Window equals list length**: When `k == len(nums)`, the result contains exactly one median (the median of the entire list).
3. **Window size of 1**: When `k == 1`, every element is its own median; the result equals `nums` as floats.
4. **Even window size**: The median is the average of the two middle elements (a float, which may not be an integer).
5. **Odd window size**: The median is the exact middle element.
6. **Duplicate values**: Duplicate values in the window are handled correctly; they each count separately when computing the median.
7. **Negative numbers**: The function handles windows containing negative numbers correctly.
8. **Floating-point inputs**: The function accepts and correctly processes float values in `nums`.
9. **Invalid `k` (k <= 0)**: Raise a `ValueError` with the message `"k must be a positive integer"`.
10. **Invalid `k` (k > len(nums))**: Raise a `ValueError` with the message `"k must not exceed the length of nums"`.
11. **Empty `nums` with k=1**: Raise a `ValueError` with the message `"k must not exceed the length of nums"` (since `k=1 > len([])=0`).
12. **Single-element list with k=1**: Returns `[float(nums[0])]`.
13. **All elements identical**: The median equals that identical value (as a float).
14. **Result values are floats**: Every element in the returned list is a `float` (not an `int`).

## Error Behavior

- If `k <= 0`, raise `ValueError("k must be a positive integer")`.
- If `k > len(nums)`, raise `ValueError("k must not exceed the length of nums")`.
- These checks should be performed before any computation.

## Examples

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# => [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]

sliding_window_median([1, 2, 3, 4], 2)
# => [1.5, 2.5, 3.5]

sliding_window_median([5], 1)
# => [5.0]
```
