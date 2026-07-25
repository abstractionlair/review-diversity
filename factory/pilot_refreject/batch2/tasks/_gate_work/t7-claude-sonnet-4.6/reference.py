def sliding_window_median(nums: list, k: int) -> list:
    """
    Return the median of every contiguous window of length k in nums.

    Raises ValueError for invalid inputs (empty list, k < 1, k > len(nums)).
    """
    # --- validation (order matters per spec) ---
    if not nums:
        raise ValueError("nums must not be empty")
    if k < 1:
        raise ValueError("k must be at least 1")
    if k > len(nums):
        raise ValueError("k must not exceed the length of nums")

    def window_median(window):
        sorted_w = sorted(window)
        n = len(sorted_w)
        mid = n // 2
        if n % 2 == 1:
            # odd: exact middle element
            return sorted_w[mid]
        else:
            # even: average of two middle elements
            return (sorted_w[mid - 1] + sorted_w[mid]) / 2.0

    result = []
    for i in range(len(nums) - k + 1):
        window = nums[i : i + k]
        result.append(window_median(window))

    return result
