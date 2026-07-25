def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous window of size k in nums.

    Returns a list of medians (as floats). Returns [] if nums is empty
    or k > len(nums). Raises ValueError if k <= 0.
    """
    if k <= 0:
        raise ValueError("k must be a positive integer")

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
