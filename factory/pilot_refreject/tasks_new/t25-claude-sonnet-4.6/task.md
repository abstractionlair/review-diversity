# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, return a list of medians — one for each window position as it slides from left to right across `nums`.

The **median** of a sorted sequence is defined as:
- If the sequence has an **odd** number of elements: the middle element.
- If the sequence has an **even** number of elements: the average of the two middle elements.

## Behavioral Requirements

1. **Normal case**: For a list of length `n` and window size `k`, the output list has exactly `n - k + 1` elements.

2. **Odd window size**: The median is the single middle element of the sorted window.

3. **Even window size**: The median is the average of the two middle elements of the sorted window.

4. **Window size 1**: Every element is its own median; the output equals the input list (as floats).

5. **Window size equals list length**: The output contains exactly one element — the median of the entire list.

6. **Duplicate values**: Windows containing repeated values must be handled correctly (duplicates are counted individually).

7. **Negative numbers**: The function must handle negative values correctly.

8. **Floating-point inputs**: The function must handle float inputs and return float medians.

9. **Empty list**: If `nums` is empty, return an empty list `[]`.

10. **Invalid window size**: If `k <= 0`, raise a `ValueError` with the message `"k must be a positive integer"`.

11. **Window larger than list**: If `k > len(nums)` and `nums` is non-empty, raise a `ValueError` with the message `"k must not exceed the length of nums"`.

12. **Single-element list with k=1**: Returns a list containing that single element as a float.

13. **All identical elements**: If all elements in every window are the same value, the median of each window equals that value.

14. **Result values are floats**: All returned medians must be of type `float`.

## Return Type

`list[float]` — a list of median values, one per window position.

## Errors

- Raise `ValueError("k must be a positive integer")` if `k <= 0`.
- Raise `ValueError("k must not exceed the length of nums")` if `k > len(nums)` and `nums` is non-empty.
