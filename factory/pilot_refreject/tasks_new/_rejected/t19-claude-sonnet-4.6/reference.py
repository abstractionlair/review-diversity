import bisect


def sliding_window_median(nums: list, k: int) -> list:
    """
    Compute the median of every contiguous window of length k in nums.

    Returns a list of floats, one per window position.
    Raises ValueError for invalid k (when nums is non-empty).
    Returns [] for empty nums.
    """
    # Empty list: return immediately regardless of k
    if len(nums) == 0:
        return []

    # Validate k for non-empty input
    if k <= 0:
        raise ValueError(f"Window size k must be positive, got {k}.")
    if k > len(nums):
        raise ValueError(
            f"Window size k={k} exceeds list length {len(nums)}."
        )

    n = len(nums)
    result = []

    # Maintain a sorted list for the current window
    window = sorted(nums[:k])

    def get_median(w, size):
        if size % 2 == 1:
            return float(w[size // 2])
        else:
            return (w[size // 2 - 1] + w[size // 2]) / 2.0

    result.append(get_median(window, k))

    for i in range(1, n - k + 1):
        # Remove the element going out of the window
        outgoing = nums[i - 1]
        pos = bisect.bisect_left(window, outgoing)
        window.pop(pos)

        # Insert the new element coming into the window
        incoming = nums[i + k - 1]
        bisect.insort(window, incoming)

        result.append(get_median(window, k))

    return result
