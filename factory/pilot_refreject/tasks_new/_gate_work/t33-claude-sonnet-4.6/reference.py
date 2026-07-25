def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous window of size k in nums.

    Returns a list of floats, one per valid window position.
    Raises ValueError if k <= 0.
    Returns [] if nums is empty or k > len(nums).
    """
    if k <= 0:
        raise ValueError(f"Window size k must be positive, got {k}")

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
