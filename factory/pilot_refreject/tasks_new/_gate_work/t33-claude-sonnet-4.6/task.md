# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` across `nums` from left to right. For each window position, compute the median of the `k` elements in the window and append it to the result list.

The function returns a list of medians, one per valid window position. The number of windows is `len(nums) - k + 1`.

## Median Definition

- If `k` is **odd**, the median is the **middle element** of the sorted window.
- If `k` is **even**, the median is the **average of the two middle elements** of the sorted window (i.e., `(sorted[k//2 - 1] + sorted[k//2]) / 2`).

The median is always returned as a `float`.

## Behavioral Requirements

1. **Basic odd window**: For a window of odd size, return the single middle element (as float).
2. **Basic even window**: For a window of even size, return the average of the two middle elements (as float).
3. **Window size equals list length**: A single window covering the whole list — return a list with exactly one median.
4. **Window size of 1**: Every element is its own window — return every element as a float.
5. **Window size equals 1 with negative numbers**: Each element (including negatives) is returned as a float.
6. **All elements identical**: Every window median equals that repeated value (as float).
7. **Duplicate values in window**: Duplicates are handled correctly when computing the sorted median.
8. **Negative and mixed numbers**: Windows containing negative numbers produce correct medians.
9. **Floating-point inputs**: The function works correctly when `nums` contains floats.
10. **Empty list**: If `nums` is empty, return an empty list `[]`.
11. **Window size larger than list length**: If `k > len(nums)`, return an empty list `[]`.
12. **Window size of 0 or negative**: If `k <= 0`, raise a `ValueError`.
13. **Single-element list, window size 1**: Return a list containing that single element as a float.
14. **Result length**: The returned list always has exactly `max(0, len(nums) - k + 1)` elements when `k >= 1`.

## Error Behavior

- Raise `ValueError` if `k <= 0`.
- Return `[]` if `nums` is empty or if `k > len(nums)`.

## Return Type

`list[float]` — every element in the returned list must be a `float`.
