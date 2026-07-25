# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the list `nums`.

## Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list of numbers `nums` and a window size `k`, slide a window of size `k` from left to right across `nums`. For each window position, compute the median of the `k` elements in that window and append it to the result list.

The result list has length `len(nums) - k + 1`.

## Median definition

- If `k` is **odd**, the median is the middle element of the sorted window.
- If `k` is **even**, the median is the **average of the two middle elements** of the sorted window.

## Behavioral requirements

1. **Normal odd-k case**: For a window of odd size `k`, return the single middle element of each sorted window.
2. **Normal even-k case**: For a window of even size `k`, return the average of the two middle elements of each sorted window.
3. **Window equals list length**: When `k == len(nums)`, the result has exactly one element — the median of the entire list.
4. **Window size 1**: When `k == 1`, every element is its own median; the result equals `nums` as a list of floats.
5. **Negative numbers**: The function must handle negative numbers correctly.
6. **Duplicate values**: Windows containing duplicate values must be handled correctly (duplicates affect the sorted order and thus the median).
7. **Floating-point inputs**: The function must accept and correctly handle float inputs.
8. **Invalid inputs — `k <= 0`**: Raise a `ValueError` with a message containing `"k must be"` if `k` is less than or equal to 0.
9. **Invalid inputs — `k > len(nums)`**: Raise a `ValueError` with a message containing `"k must be"` if `k` is greater than `len(nums)`.
10. **Empty list with `k == 0`**: An empty `nums` with `k == 0` should raise `ValueError` (since `k <= 0`).
11. **Single-element list**: When `nums` has exactly one element and `k == 1`, the result is a list containing that single element as a float.
12. **All identical elements**: When all elements in `nums` are the same value, every window median equals that value.
13. **Result values are floats**: Every element in the returned list must be of type `float`.

## Error behavior

- Raise `ValueError` if `k <= 0`.
- Raise `ValueError` if `k > len(nums)`.
- The `ValueError` message must contain the substring `"k must be"`.

## Example

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# => [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]

sliding_window_median([1, 2, 3, 4], 2)
# => [1.5, 2.5, 3.5]
```
