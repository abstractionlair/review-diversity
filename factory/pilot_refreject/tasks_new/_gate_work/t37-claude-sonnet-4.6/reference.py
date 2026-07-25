def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous window of length k in nums.

    Returns a list of floats of length len(nums) - k + 1.

    Raises ValueError for invalid k values or k exceeding list length.
    """
    if k <= 0:
        raise ValueError("k must be a positive integer")

    if len(nums) == 0:
        return []

    if k > len(nums):
        raise ValueError("k must not exceed the length of nums")

    result = []
    for i in range(len(nums) - k + 1):
        window = sorted(nums[i:i + k])
        if k % 2 == 1:
            median = float(window[k // 2])
        else:
            median = (window[k // 2 - 1] + window[k // 2]) / 2.0
        result.append(median)

    return result
