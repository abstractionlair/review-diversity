# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` across `nums` from left to right and compute the median of each window position. Return a list of medians, one per window position.

The median is defined as:
- If the window has an **odd** number of elements, the median is the **middle element** when sorted.
- If the window has an **even** number of elements, the median is the **average of the two middle elements** when sorted.

## Behavioral Requirements

1. **Normal case**: For a list of length `n` and window size `k`, the output list has exactly `n - k + 1` elements.
2. **Odd window size**: The median is the single middle element of the sorted window.
3. **Even window size**: The median is the average of the two middle elements of the sorted window (result may be a float).
4. **Window size 1**: Every element is its own median; the output equals the input as a list of floats.
5. **Window size equals list length**: There is exactly one window covering the entire list; return a single-element list containing the median of all elements.
6. **Window size larger than list length**: Raise a `ValueError` with the message `"k must be between 1 and len(nums) inclusive"`.
7. **Window size less than 1**: Raise a `ValueError` with the message `"k must be between 1 and len(nums) inclusive"`.
8. **Empty list with k=0**: Raise a `ValueError` with the message `"k must be between 1 and len(nums) inclusive"`.
9. **Empty list with k=1**: Raise a `ValueError` with the message `"k must be between 1 and len(nums) inclusive"` (since `k > len(nums)` when `len(nums) == 0`).
10. **Duplicate values**: Windows containing duplicate values are handled correctly; duplicates are preserved in the sorted window.
11. **Negative numbers**: Negative values are handled correctly.
12. **Floating-point inputs**: The function accepts and correctly processes float inputs.
13. **Single-element list with k=1**: Returns a list containing that single element as a float.

## Error Behavior

- Raise `ValueError("k must be between 1 and len(nums) inclusive")` if `k < 1` or `k > len(nums)`.
- This covers: `k=0`, negative `k`, `k` larger than the list, and any empty list (since no valid `k` exists for an empty list).

## Examples

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# → [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]

sliding_window_median([1, 2, 3, 4], 2)
# → [1.5, 2.5, 3.5]

sliding_window_median([5], 1)
# → [5.0]
```
