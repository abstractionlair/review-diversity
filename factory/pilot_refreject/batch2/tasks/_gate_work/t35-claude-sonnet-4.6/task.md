# Task: Sliding Window Minimum

## Overview

Implement a function `sliding_window_minimum(arr, k)` that computes the minimum value in every contiguous subarray (window) of length `k` in the given list.

## Function Signature

```python
def sliding_window_minimum(arr: list[int], k: int) -> list[int]:
```

## Parameters

- `arr`: A list of integers (may be empty).
- `k`: A positive integer specifying the window size.

## Return Value

Returns a list of integers where each element is the minimum value of the corresponding window of length `k`. The result list has length `max(0, len(arr) - k + 1)`.

## Error Behavior

- If `k` is less than or equal to 0, raise a `ValueError` with the message `"k must be a positive integer"`.
- If `k` is greater than `len(arr)` and `arr` is non-empty, return an empty list.

## Behavioral Requirements

1. **Normal case**: For a window of size `k` sliding over `arr`, each output element is the minimum of exactly `k` consecutive elements.
2. **Window equals array length**: When `k == len(arr)`, return a single-element list containing the minimum of the entire array.
3. **Window size 1**: When `k == 1`, the output equals the input (every element is its own window minimum).
4. **Empty array**: When `arr` is empty, return an empty list (regardless of `k`, as long as `k > 0`).
5. **k greater than array length**: When `k > len(arr)` and `arr` is non-empty, return an empty list.
6. **Duplicate values**: Windows containing duplicate values return the correct (possibly repeated) minimum.
7. **Negative numbers**: The function handles arrays containing negative integers correctly.
8. **All identical elements**: When all elements are the same, every window minimum equals that value.
9. **Single-element array with k=1**: Returns a list containing that single element.
10. **Decreasing array**: Correctly finds the minimum in each window even when the array is monotonically decreasing.
11. **Invalid k=0**: Raises `ValueError` with message `"k must be a positive integer"`.
12. **Invalid negative k**: Raises `ValueError` with message `"k must be a positive integer"`.
