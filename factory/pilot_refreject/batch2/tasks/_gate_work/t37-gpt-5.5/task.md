# Task: Sliding Window Maximum

Implement the function:

```python
def sliding_window_max(nums: list[int], k: int) -> list[int]:
```

Given a list of integers `nums` and a window size `k`, return a list containing the maximum value in each contiguous window of length `k`, moving from left to right across `nums`.

For example:

```python
sliding_window_max([1, 3, 2, 5, 4], 3)
# returns [3, 5, 5]
```

The windows are:

- `[1, 3, 2]` -> maximum `3`
- `[3, 2, 5]` -> maximum `5`
- `[2, 5, 4]` -> maximum `5`

## Behavioral requirements

- The function must return one maximum for every contiguous sublist of length `k`.
- The output order must match the left-to-right order of the windows.
- If `k == 1`, the result must contain the same values as `nums` in the same order.
- If `k == len(nums)`, the result must contain exactly one value: the maximum of the entire list.
- If `k > len(nums)`, return an empty list.
- If `nums` is empty and `k` is positive, return an empty list.
- Duplicate values must be handled correctly; repeated maximum values may appear in the output.
- Negative integers must be handled correctly.
- `k` must be an `int`, but `bool` is not considered a valid integer for this function.
  - If `k` is not an `int`, or if `k` is a `bool`, raise `TypeError`.
- If `k <= 0`, raise `ValueError`.
- You may assume every element of `nums` is an integer.
