# Task: Sliding Window Median

## Description

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

The **median** of a list of numbers is defined as:
- If the list has an **odd** number of elements, the median is the **middle element** when sorted.
- If the list has an **even** number of elements, the median is the **average of the two middle elements** when sorted.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

### Parameters
- `nums`: A list of numbers (integers or floats).
- `k`: A positive integer representing the window size.

### Return Value
Returns a list of floats (or integers) of length `len(nums) - k + 1`, where element `i` is the median of `nums[i : i + k]`.

### Error Behavior
- If `k` is less than 1, raise a `ValueError` with the message `"k must be at least 1"`.
- If `k` is greater than `len(nums)`, raise a `ValueError` with the message `"k must not exceed the length of nums"`.

## Behavioral Requirements

1. **Basic operation**: For a window of size `k`, the result contains `len(nums) - k + 1` medians.
2. **Odd window size**: The median is the exact middle element of the sorted window (no averaging).
3. **Even window size**: The median is the arithmetic mean of the two central elements of the sorted window.
4. **Window size equals array length**: Returns a single-element list containing the median of the entire array.
5. **Window size of 1**: Every element is its own median; the result equals `nums` (as floats/ints).
6. **Duplicate values**: Windows containing repeated values must be handled correctly (duplicates count as separate elements).
7. **Negative numbers**: Works correctly with negative values.
8. **Floating-point inputs**: Works correctly when `nums` contains floats.
9. **Single-element list with k=1**: Returns a list containing that single element.
10. **`k < 1` raises `ValueError`** with the exact message `"k must be at least 1"`.
11. **`k > len(nums)` raises `ValueError`** with the exact message `"k must not exceed the length of nums"`.
12. **Even-length full array**: When `k == len(nums)` and the array length is even, the median is the average of the two middle elements.
13. **Mixed positive and negative numbers in window**: The median is computed on the sorted window, not the insertion order.
