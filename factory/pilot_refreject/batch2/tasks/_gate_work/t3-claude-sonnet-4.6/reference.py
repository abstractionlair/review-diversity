def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous window of size k in nums.

    Parameters
    ----------
    nums : list of int or float
    k    : positive integer window size

    Returns
    -------
    list of float — one median per window, left to right
    """
    if k <= 0:
        raise ValueError("k must be a positive integer")
    if k > len(nums):
        raise ValueError("k must not exceed the length of nums")

    result = []
    n = len(nums)

    for i in range(n - k + 1):
        window = sorted(nums[i:i + k])
        if k % 2 == 1:
            median = float(window[k // 2])
        else:
            median = (window[k // 2 - 1] + window[k // 2]) / 2.0
        result.append(median)

    return result
