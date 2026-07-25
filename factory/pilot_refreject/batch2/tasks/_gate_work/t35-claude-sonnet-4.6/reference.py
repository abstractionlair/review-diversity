from collections import deque


def sliding_window_minimum(arr: list[int], k: int) -> list[int]:
    """
    Compute the minimum value in every contiguous window of length k.

    Args:
        arr: List of integers.
        k:   Window size (must be a positive integer).

    Returns:
        List of minimums for each window of length k.

    Raises:
        ValueError: If k <= 0.
    """
    if k <= 0:
        raise ValueError("k must be a positive integer")

    n = len(arr)
    if n == 0 or k > n:
        return []

    # Use a deque to maintain indices of useful elements.
    # The deque stores indices in increasing order, and the values at those
    # indices are in non-decreasing order (front is always the current minimum).
    dq: deque[int] = deque()
    result: list[int] = []

    for i in range(n):
        # Remove indices that are outside the current window.
        while dq and dq[0] < i - k + 1:
            dq.popleft()

        # Remove indices from the back whose values are >= arr[i],
        # since arr[i] is smaller and will be in the window longer.
        while dq and arr[dq[-1]] >= arr[i]:
            dq.pop()

        dq.append(i)

        # Once we have processed at least k elements, record the window minimum.
        if i >= k - 1:
            result.append(arr[dq[0]])

    return result
