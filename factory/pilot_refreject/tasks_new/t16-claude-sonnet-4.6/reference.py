def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous subarray of length k in nums.

    Returns a list of medians (floats). The result has len(nums) - k + 1 elements.
    For odd k, the median is the middle element of the sorted window.
    For even k, the median is the average of the two middle elements.

    Raises:
        TypeError: if nums is not a list.
        ValueError: if k <= 0.
    """
    if not isinstance(nums, list):
        raise TypeError("nums must be a list")
    if k <= 0:
        raise ValueError("k must be a positive integer")

    n = len(nums)
    if k > n:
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
