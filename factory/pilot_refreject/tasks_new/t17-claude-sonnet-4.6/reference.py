def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous window of length k in nums.

    Parameters
    ----------
    nums : list of float/int
    k    : positive integer window size

    Returns
    -------
    list of float, length len(nums) - k + 1
    """
    if k <= 0:
        raise ValueError("k must be a positive integer")
    if k > len(nums):
        raise ValueError("k must not exceed the length of nums")

    def window_median(window):
        sorted_w = sorted(window)
        n = len(sorted_w)
        mid = n // 2
        if n % 2 == 1:
            return float(sorted_w[mid])
        else:
            return (sorted_w[mid - 1] + sorted_w[mid]) / 2.0

    results = []
    for i in range(len(nums) - k + 1):
        results.append(window_median(nums[i : i + k]))
    return results
