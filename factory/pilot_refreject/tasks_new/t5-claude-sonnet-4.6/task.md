# Task: Sliding Window Median

## Overview

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` across `nums` from left to right and compute the median of each window position. Return a list of medians, one per window position.

The number of windows is `len(nums) - k + 1`.

## Median Definition

- Sort the window's elements.
- If `k` is **odd**, the median is the middle element (index `k // 2` in the sorted window).
- If `k` is **even**, the median is the **average of the two middle elements** (indices `k // 2 - 1` and `k // 2` in the sorted window).

## Behavioral Requirements

1. **Normal case (odd k):** For `nums = [1, 3, -1, -3, 5, 3, 6, 7]` and `k = 3`, return `[1.0, -1.0, -1.0, 3.0, 5.0, 6.0]`.
2. **Normal case (even k):** For `nums = [1, 2, 3, 4]` and `k = 2`, return `[1.5, 2.5, 3.5]`.
3. **Window equals list length:** If `k == len(nums)`, return a single-element list containing the median of the entire list.
4. **Window of size 1:** If `k == 1`, return a list equal to `[float(x) for x in nums]` — every element is its own median.
5. **Empty list:** If `nums` is empty, return an empty list `[]`.
6. **Single-element list:** If `nums` has exactly one element and `k == 1`, return a list with that single element as a float.
7. **List with duplicate values:** Duplicates must be handled correctly; e.g., `nums = [3, 3, 3, 3]`, `k = 2` returns `[3.0, 3.0, 3.0]`.
8. **Negative numbers:** Windows containing negative numbers must produce correct medians.
9. **Even k spanning the full list:** For `nums = [1, 2, 3, 4]` and `k = 4`, return `[2.5]` (average of 2nd and 3rd sorted elements, i.e., `2` and `3`).
10. **Invalid k (k <= 0):** Raise a `ValueError` with a descriptive message.
11. **Invalid k (k > len(nums)):** Raise a `ValueError` with a descriptive message.
12. **Floating-point inputs:** The function must accept and correctly handle float values in `nums`.
13. **All same elements:** If all elements in every window are identical, each median equals that value as a float.

## Return Type

`list[float]` — all returned medians must be `float` values (not `int`).

## Error Behavior

- Raise `ValueError` if `k <= 0`.
- Raise `ValueError` if `k > len(nums)` **and** `nums` is non-empty.
- Do **not** raise an error for an empty `nums` with any `k` value — just return `[]`.
