def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous window of size k in nums.

    Returns a list of floats. Raises ValueError if k <= 0.
    """
    if k <= 0:
        raise ValueError("k must be a positive integer")

    n = len(nums)

    # If the list is empty or k is larger than the list, return empty
    if n == 0 or k > n:
        return []

    result = []

    for i in range(n - k + 1):
        window = sorted(nums[i:i + k])
        if k % 2 == 1:
            # Odd window: take the middle element
            median = float(window[k // 2])
        else:
            # Even window: average the two middle elements
            mid = k // 2
            median = (window[mid - 1] + window[mid]) / 2.0
        result.append(median)

    return result
