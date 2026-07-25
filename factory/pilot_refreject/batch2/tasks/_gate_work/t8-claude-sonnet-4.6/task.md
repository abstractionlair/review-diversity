# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, return a list of medians, one for each window position. The window slides one position at a time from left to right.

The **median** of a window is defined as:
- If `k` is **odd**: the middle element when the window is sorted.
- If `k` is **even**: the **average** of the two middle elements when the window is sorted.

## Parameters

- `nums`: A list of integers or floats. May be empty.
- `k`: A positive integer representing the window size.

## Return Value

A list of floats (or integers) with length `max(0, len(nums) - k + 1)`.

## Behavioral Requirements

1. **Basic odd window**: For a window of odd size `k`, the median is the element at index `k // 2` in the sorted window.

2. **Basic even window**: For a window of even size `k`, the median is the average of elements at indices `k // 2 - 1` and `k // 2` in the sorted window.

3. **Window size equals array length**: A single median is returned (list of length 1).

4. **Window size of 1**: Every element is its own median; return a copy of `nums` as floats.

5. **Empty input list**: Return an empty list `[]`.

6. **Window size larger than array length**: Return an empty list `[]`.

7. **All elements identical**: Every window median equals that repeated value.

8. **Negative numbers**: Medians are computed correctly for negative values.

9. **Duplicate values in window**: Sorting is stable and duplicates are handled correctly; the median reflects the correct sorted position.

10. **Floating-point inputs**: The function accepts and correctly handles float values in `nums`.

11. **Window size `k = 2`**: The median is the average of each consecutive pair.

12. **Result list length**: The returned list always has exactly `len(nums) - k + 1` elements when `k <= len(nums)`, and `0` elements when `k > len(nums)`.

## Error Behavior

- If `k` is less than 1, raise a `ValueError` with the message `"k must be at least 1"`.
- If `nums` is not a list, raise a `TypeError` with the message `"nums must be a list"`.

## Example

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# => [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]

sliding_window_median([1, 2, 3, 4], 2)
# => [1.5, 2.5, 3.5]
```
