def sliding_window_median(nums: list, k: int) -> list:
    """
    Returns a list of medians for every contiguous window of length k in nums.

    Raises ValueError if k < 1 or k > len(nums).
    """
    if k < 1:
        raise ValueError("k must be at least 1")
    if k > len(nums):
        raise ValueError("k must not exceed the length of nums")

    result = []
    for i in range(len(nums) - k + 1):
        window = sorted(nums[i : i + k])
        if k % 2 == 1:
            # Odd window size: exact middle element
            median = window[k // 2]
        else:
            # Even window size: average of two middle elements
            mid = k // 2
            median = (window[mid - 1] + window[mid]) / 2
        result.append(median)

    return result
