def sliding_window_median(nums, k):
    """
    Compute the median of every contiguous window of length k in nums.

    Returns a list of medians (floats), one per window position.
    Raises ValueError if k < 1, TypeError if nums is not a list.
    """
    if not isinstance(nums, list):
        raise TypeError("nums must be a list")
    if k < 1:
        raise ValueError("k must be at least 1")

    n = len(nums)
    if n == 0 or k > n:
        return []

    result = []
    for i in range(n - k + 1):
        window = sorted(nums[i:i + k])
        if k % 2 == 1:
            median = float(window[k // 2])
        else:
            median = (window[k // 2 - 1] + window[k // 2]) / 2.0
        result.append(median)

    return result
