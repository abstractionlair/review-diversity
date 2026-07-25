# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in a list of numbers.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Description

Given a list `nums` and a window size `k`, slide a window of size `k` from left to right across the list. For each window position, compute the **median** of the `k` elements in that window and append it to the result list.

The result list has length `len(nums) - k + 1`.

## Median Definition

- If `k` is **odd**, the median is the **middle element** when the window's elements are sorted.
- If `k` is **even**, the median is the **average of the two middle elements** when the window's elements are sorted.

## Behavioral Requirements

1. **Normal odd-k case**: For a window of odd size `k`, return the single middle value of the sorted window.
2. **Normal even-k case**: For a window of even size `k`, return the average of the two middle sorted values.
3. **Single element window** (`k == 1`): Every element is its own median; the result is a copy of `nums`.
4. **Window equals full array** (`k == len(nums)`): The result has exactly one element — the median of the entire array.
5. **Duplicate values**: Windows containing duplicate numbers must be handled correctly (duplicates count as separate elements).
6. **Negative numbers**: Works correctly when `nums` contains negative values.
7. **Floating-point inputs**: Works correctly when `nums` contains float values.
8. **Even-k median is a float**: When `k` is even and the two middle elements do not sum to an even integer, the result must be an exact average (e.g., `(3 + 4) / 2 == 3.5`).
9. **Empty list**: If `nums` is empty, return an empty list `[]`.
10. **`k` larger than the list length**: If `k > len(nums)`, return an empty list `[]`.
11. **`k` equal to zero or negative**: Raise a `ValueError` with the message `"k must be a positive integer"`.
12. **Result length**: The number of medians returned is exactly `max(0, len(nums) - k + 1)` for valid `k`.

## Error Behavior

- Raise `ValueError("k must be a positive integer")` if `k <= 0`.
- For `k > len(nums)` or empty `nums`, return `[]` (no error).

## Examples

```python
sliding_window_median([1, 3, -1, -3, 5, 3, 6, 7], 3)
# Windows: [1,3,-1]->1, [3,-1,-3]->-1, [-1,-3,5]->-1, [-3,5,3]->3, [5,3,6]->5, [3,6,7]->6
# Returns: [1.0, -1.0, -1.0, 3.0, 5.0, 6.0]

sliding_window_median([1, 2, 3, 4], 2)
# Windows: [1,2]->1.5, [2,3]->2.5, [3,4]->3.5
# Returns: [1.5, 2.5, 3.5]

sliding_window_median([], 3)
# Returns: []

sliding_window_median([5], 1)
# Returns: [5.0]
```
