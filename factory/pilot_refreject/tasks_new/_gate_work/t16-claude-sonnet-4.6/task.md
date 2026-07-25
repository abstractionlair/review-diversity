# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in a list of numbers.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Parameters

- `nums`: A list of integers or floats.
- `k`: A positive integer representing the window size.

## Return Value

Returns a list of floats (or ints) containing the median of each window position. The result has `len(nums) - k + 1` elements.

- For a window of **odd** size `k`, the median is the **middle element** when the window is sorted.
- For a window of **even** size `k`, the median is the **average of the two middle elements** when the window is sorted.

## Behavioral Requirements

1. **Normal case**: For `nums = [1, 3, -1, -3, 5, 3, 6, 7]` and `k = 3`, the result is `[1.0, -1.0, -1.0, 3.0, 5.0, 6.0]`.
2. **Even window size**: For `nums = [1, 2, 3, 4]` and `k = 2`, the result is `[1.5, 2.5, 3.5]`.
3. **Window equals array length**: For `nums = [3, 1, 2]` and `k = 3`, the result is `[2.0]`.
4. **Window size 1**: For any list `nums` with `k = 1`, the result equals `nums` converted to floats (each element is its own median). For example, `[1, 5, 3]` with `k = 1` gives `[1.0, 5.0, 3.0]`.
5. **Single element list**: For `nums = [42]` and `k = 1`, the result is `[42.0]`.
6. **All identical elements**: For `nums = [5, 5, 5, 5]` and `k = 2`, the result is `[5.0, 5.0, 5.0]`.
7. **Negative numbers**: The function must handle lists containing negative numbers correctly.
8. **Duplicate values in window**: Windows may contain duplicate values; sorting must preserve all copies.
9. **Empty list**: If `nums` is an empty list, return an empty list `[]`.
10. **k equals 1 with a single element**: For `nums = [7]` and `k = 1`, return `[7.0]`.
11. **Float inputs**: For `nums = [1.5, 2.5, 3.5]` and `k = 2`, the result is `[2.0, 3.0]`.
12. **Even window with even-count ties**: For `nums = [2, 2, 2, 2]` and `k = 4`, the result is `[2.0]`.
13. **k larger than len(nums)**: If `k > len(nums)`, return an empty list `[]`.

## Error Behavior

- If `k` is less than 1 (i.e., `k <= 0`), raise a `ValueError` with the message `"k must be a positive integer"`.
- If `nums` is not a list, raise a `TypeError` with the message `"nums must be a list"`.
