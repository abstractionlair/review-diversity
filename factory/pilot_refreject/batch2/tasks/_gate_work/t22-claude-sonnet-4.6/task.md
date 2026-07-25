# Task: Sliding Window Minimum

Implement a function `sliding_window_minimum` that computes the minimum value in every contiguous window of a given size over a list of integers.

## Function Signature

```python
def sliding_window_minimum(nums: list[int], k: int) -> list[int]:
```

### Parameters
- `nums`: A list of integers (may be empty, may contain negative numbers or duplicates).
- `k`: A positive integer representing the window size.

### Return Value
Returns a list of integers where the `i`-th element is the minimum of `nums[i : i + k]`.

The result list has length `max(0, len(nums) - k + 1)`.

## Behavioral Requirements

1. **Basic case**: For a normal list and window size `k`, return a list of minimums for each window of size `k`.

2. **Window size equals list length**: When `k == len(nums)`, return a single-element list containing the minimum of the entire list.

3. **Window size of 1**: When `k == 1`, every element is its own window; return a copy of `nums`.

4. **Window size larger than list length**: When `k > len(nums)` and `nums` is non-empty, return an empty list `[]`.

5. **Empty input list**: When `nums` is empty, return an empty list `[]` regardless of `k`.

6. **Negative numbers**: The function must correctly handle lists containing negative integers, including cases where the minimum is negative.

7. **Duplicate values**: The function must correctly handle lists with repeated values, including when the minimum value appears multiple times.

8. **Invalid `k`**: If `k` is less than or equal to 0, raise a `ValueError` with the message `"k must be a positive integer"`.

9. **Single-element list**: When `nums` has exactly one element and `k == 1`, return a list containing that single element.

10. **Monotonically increasing input**: The function must correctly return the first element of each window when the input is strictly increasing.

11. **Monotonically decreasing input**: The function must correctly return the last element of each window when the input is strictly decreasing.

## Example

```python
sliding_window_minimum([3, 1, 2, 5, 4], 3)
# => [1, 1, 2]

sliding_window_minimum([5, 3, 1, 2, 4], 2)
# => [3, 1, 1, 2]

sliding_window_minimum([], 3)
# => []

sliding_window_minimum([7], 1)
# => [7]
```
