import bisect


def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous window of length k in nums.

    Returns a list of float medians, one per window position.
    Raises ValueError for invalid k values or k exceeding list length.
    """
    if k <= 0:
        raise ValueError("k must be a positive integer")

    if len(nums) == 0:
        return []

    if k > len(nums):
        raise ValueError("k must not exceed the length of nums")

    result = []
    # Maintain a sorted list of the current window's elements
    window = sorted(nums[:k])

    def get_median(sorted_window):
        n = len(sorted_window)
        mid = n // 2
        if n % 2 == 1:
            return float(sorted_window[mid])
        else:
            return (sorted_window[mid - 1] + sorted_window[mid]) / 2.0

    result.append(get_median(window))

    for i in range(k, len(nums)):
        # Remove the element going out of the window
        outgoing = nums[i - k]
        idx = bisect.bisect_left(window, outgoing)
        window.pop(idx)

        # Insert the new element
        incoming = nums[i]
        bisect.insort(window, incoming)

        result.append(get_median(window))

    return result
