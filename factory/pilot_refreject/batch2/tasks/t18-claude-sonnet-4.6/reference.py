def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous window of size k in nums.

    Returns a list of floats of length len(nums) - k + 1.

    Raises ValueError if k <= 0 or k > len(nums).
    """
    if k <= 0:
        raise ValueError("k must be positive (got {})".format(k))
    if k > len(nums):
        raise ValueError("k exceeds the length of nums ({} > {})".format(k, len(nums)))

    result = []
    for i in range(len(nums) - k + 1):
        window = sorted(nums[i:i + k])
        if k % 2 == 1:
            median = float(window[k // 2])
        else:
            median = (window[k // 2 - 1] + window[k // 2]) / 2.0
        result.append(median)

    return result
