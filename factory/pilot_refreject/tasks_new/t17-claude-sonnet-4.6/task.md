# Task: Sliding Window Median

Implement a function `sliding_window_median(nums, k)` that computes the median of every contiguous subarray (window) of length `k` in the input list `nums`.

## Function Signature

```python
def sliding_window_median(nums: list[float], k: int) -> list[float]:
```

## Parameters

- `nums`: A list of numbers (integers or floats).
- `k`: A positive integer representing the window size.

## Return Value

Returns a list of floats. The list has `len(nums) - k + 1` elements, where element `i` is the median of `nums[i : i + k]`.

**Median definition:**
- If the window has an **odd** number of elements, the median is the middle value when sorted.
- If the window has an **even** number of elements, the median is the **average of the two middle values** when sorted.

## Error Behavior

- If `k <= 0`, raise a `ValueError` with the message `"k must be a positive integer"`.
- If `k > len(nums)`, raise a `ValueError` with the message `"k must not exceed the length of nums"`.
- If `nums` is empty and `k == 1`, raise a `ValueError` with the message `"k must not exceed the length of nums"` (since `len(nums) == 0 < k == 1`).

## Behavioral Requirements

1. **Single element window (`k == 1`):** Each element is its own median; the result has the same length as `nums`.
2. **Window equals full array (`k == len(nums)`):** Returns a single-element list containing the median of the entire array.
3. **Odd `k`:** The median is the exact middle element of the sorted window (no averaging).
4. **Even `k`:** The median is the average of the two central elements of the sorted window.
5. **Duplicate values:** Duplicates are handled correctly; repeated values contribute multiple times to the sorted window.
6. **Negative numbers:** Windows containing negative numbers produce correct medians.
7. **Floating-point inputs:** The function accepts and correctly processes float values.
8. **Result length:** The returned list always has exactly `len(nums) - k + 1` elements.
9. **`k <= 0`:** Raises `ValueError` with the exact message `"k must be a positive integer"`.
10. **`k > len(nums)`:** Raises `ValueError` with the exact message `"k must not exceed the length of nums"`.
11. **Single-element input with `k == 1`:** Returns a list containing that single element as a float.
12. **All identical elements:** Every window median equals that repeated value.

