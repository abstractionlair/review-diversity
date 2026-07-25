def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous subarray of length k in nums.

    Returns a list of medians (as floats) for each window position.
    Raises ValueError if k < 1 or k > len(nums).
    """
    n = len(nums)

    if k < 1 or k > n:
        raise ValueError("k must be between 1 and len(nums) inclusive")

    result = []

    for i in range(n - k + 1):
        window = sorted(nums[i:i + k])
        if k % 2 == 1:
            median = float(window[k // 2])
        else:
            median = (window[k // 2 - 1] + window[k // 2]) / 2.0
        result.append(median)

    return result
