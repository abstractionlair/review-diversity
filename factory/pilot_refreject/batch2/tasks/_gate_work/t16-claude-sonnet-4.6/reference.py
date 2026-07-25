def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous window of length k in nums.

    Returns a list of floats of length len(nums) - k + 1.
    Raises ValueError for invalid k (k <= 0 or k > len(nums) when nums is non-empty).
    Returns [] for empty nums.
    """
    if not nums:
        return []

    if k <= 0:
        raise ValueError(f"Window size k must be positive, got {k}.")
    if k > len(nums):
        raise ValueError(
            f"Window size k={k} is larger than the array length {len(nums)}."
        )

    def get_median(window):
        sorted_window = sorted(window)
        n = len(sorted_window)
        mid = n // 2
        if n % 2 == 1:
            return float(sorted_window[mid])
        else:
            return (sorted_window[mid - 1] + sorted_window[mid]) / 2.0

    result = []
    # Use a list to represent the current window
    window = list(nums[:k])
    result.append(get_median(window))

    for i in range(k, len(nums)):
        # Slide the window: remove the oldest element, add the new one
        window.pop(0)
        window.append(nums[i])
        result.append(get_median(window))

    return result
