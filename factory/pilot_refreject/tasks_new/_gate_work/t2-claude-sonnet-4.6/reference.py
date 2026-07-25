def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous subarray of length k in nums.

    Returns a list of floats of length len(nums) - k + 1.
    Raises ValueError if k <= 0 or k > len(nums) (when nums is non-empty).
    Returns [] if nums is empty.
    """
    if not nums:
        return []

    if k <= 0:
        raise ValueError(f"Window size k must be positive, got {k}")
    if k > len(nums):
        raise ValueError(
            f"Window size k ({k}) cannot exceed the length of nums ({len(nums)})"
        )

    def window_median(window):
        sorted_window = sorted(window)
        n = len(sorted_window)
        if n % 2 == 1:
            return float(sorted_window[n // 2])
        else:
            return (sorted_window[n // 2 - 1] + sorted_window[n // 2]) / 2.0

    result = []
    for i in range(len(nums) - k + 1):
        window = nums[i : i + k]
        result.append(window_median(window))

    return result
