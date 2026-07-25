from collections import deque


def sliding_window_minimum(nums: list[int], k: int) -> list[int]:
    """
    Compute the minimum value in every contiguous window of size k.

    Uses a monotonic deque for O(n) time complexity.
    """
    if k <= 0:
        raise ValueError("k must be a positive integer")

    n = len(nums)
    if n == 0 or k > n:
        return []

    # Deque stores indices; front always holds the index of the current window minimum.
    # Indices in the deque are in increasing order, and their corresponding values
    # are also in non-decreasing order (monotonic increasing deque of values).
    dq: deque[int] = deque()
    result: list[int] = []

    for i, val in enumerate(nums):
        # Remove indices that are outside the current window
        while dq and dq[0] < i - k + 1:
            dq.popleft()

        # Remove indices from the back whose values are >= current value,
        # since they can never be the minimum while val is still in the window.
        while dq and nums[dq[-1]] >= val:
            dq.pop()

        dq.append(i)

        # Start recording results once the first full window is complete
        if i >= k - 1:
            result.append(nums[dq[0]])

    return result
