def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous window of size k in nums.

    Returns a list of floats of length max(0, len(nums) - k + 1).
    Raises TypeError if k is not an integer.
    Raises ValueError if k <= 0.
    """
    # Type check before value check
    if not isinstance(k, int) or isinstance(k, bool):
        raise TypeError("k must be an integer")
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
