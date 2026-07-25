# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` from left to right across `nums`. For each window position, compute the **median** of the `k` elements in that window and append it to the result list.

The result list has length `len(nums) - k + 1`.

## Median Definition

- If `k` is **odd**, the median is the **middle element** of the sorted window.
- If `k` is **even**, the median is the **average of the two middle elements** of the sorted window (i.e., `(sorted[k//2 - 1] + sorted[k//2]) / 2`).
- The median is always returned as a **float**.

## Behavioral Requirements

1. **Normal odd-k case**: For a window of odd size, return the single middle element (as float).
2. **Normal even-k case**: For a window of even size, return the average of the two middle elements (as float).
3. **Window size equals list length**: Only one window exists; return a list with a single median.
4. **Window size of 1**: Every element is its own window; the result is a float version of every element.
5. **All elements identical**: Every window median equals that repeated value (as float).
6. **Negative numbers**: Medians are computed correctly when elements are negative or mixed negative/positive.
7. **Floating-point inputs**: The function accepts and correctly processes float inputs.
8. **Window size larger than list length**: Raise a `ValueError` with the message `"k must be between 1 and len(nums)"`.
9. **Window size less than 1 (k < 1)**: Raise a `ValueError` with the message `"k must be between 1 and len(nums)"`.
10. **Empty list with k=1**: Raise a `ValueError` with the message `"k must be between 1 and len(nums)"`.
11. **Duplicate values in window**: Duplicates are handled correctly; sorting places duplicates adjacently so the median accounts for them.
12. **Single-element list with k=1**: Returns a list containing that single element as a float.
13. **Result values are always floats**: Every element in the returned list is of type `float`, even when the median is a whole number.

## Error Behavior

- If `k < 1` or `k > len(nums)`, raise `ValueError("k must be between 1 and len(nums)")`.
- This includes the case where `nums` is empty (since any `k >= 1` would exceed `len(nums) == 0`).

## Examples

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# → [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]

sliding_window_median([1, 2, 3, 4], 2)
# → [1.5, 2.5, 3.5]

sliding_window_median([5], 1)
# → [5.0]
```
