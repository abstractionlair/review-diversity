def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous window of size k in nums.

    Returns a list of floats of length len(nums) - k + 1.

    Raises ValueError for invalid inputs.
    """
    if k <= 0:
        raise ValueError(f"k must be a positive integer, got {k}")
    if len(nums) == 0:
        raise ValueError("nums must not be empty")
    if k > len(nums):
        raise ValueError(
            f"k ({k}) must not be greater than the length of nums ({len(nums)})"
        )

    result = []
    for i in range(len(nums) - k + 1):
        window = sorted(nums[i : i + k])
        if k % 2 == 1:
            median = float(window[k // 2])
        else:
            median = float(window[k // 2 - 1] + window[k // 2]) / 2.0
        result.append(median)

    return result
