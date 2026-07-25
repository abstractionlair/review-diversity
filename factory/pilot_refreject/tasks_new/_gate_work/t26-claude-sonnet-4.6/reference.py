def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous window of size k in nums.

    Returns a list of medians (as floats) of length len(nums) - k + 1.
    """
    if k < 1:
        raise ValueError("k must be at least 1")

    if len(nums) == 0:
        return []

    if k > len(nums):
        raise ValueError("k must not exceed the length of nums")

    def get_median(window):
        sorted_window = sorted(window)
        n = len(sorted_window)
        mid = n // 2
        if n % 2 == 1:
            return float(sorted_window[mid])
        else:
            return (sorted_window[mid - 1] + sorted_window[mid]) / 2.0

    result = []
    for i in range(len(nums) - k + 1):
        window = nums[i:i + k]
        result.append(get_median(window))

    return result
