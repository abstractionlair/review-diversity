def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous window of length k in nums.

    Returns a list of floats, one per window position.
    Raises ValueError for invalid k.
    """
    # Handle empty list before checking k validity
    if len(nums) == 0:
        return []

    if k <= 0:
        raise ValueError(f"k must be a positive integer, got {k}")
    if k > len(nums):
        raise ValueError(
            f"k ({k}) must not exceed the length of nums ({len(nums)})"
        )

    result = []
    num_windows = len(nums) - k + 1

    for i in range(num_windows):
        window = sorted(nums[i : i + k])
        if k % 2 == 1:
            # Odd: take middle element
            median = float(window[k // 2])
        else:
            # Even: average the two middle elements
            mid_right = k // 2
            mid_left = mid_right - 1
            median = float((window[mid_left] + window[mid_right]) / 2)
        result.append(median)

    return result
