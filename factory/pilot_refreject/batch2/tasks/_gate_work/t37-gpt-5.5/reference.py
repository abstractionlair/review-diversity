__all__ = ["sliding_window_max"]


def sliding_window_max(nums: list[int], k: int) -> list[int]:
    if not isinstance(k, int) or isinstance(k, bool):
        raise TypeError("k must be an int and not a bool")
    if k <= 0:
        raise ValueError("k must be positive")

    n = len(nums)
    if n == 0 or k > n:
        return []

    maxima = []
    candidates = []

    for index, value in enumerate(nums):
        while candidates and candidates[0] <= index - k:
            candidates.pop(0)

        while candidates and nums[candidates[-1]] <= value:
            candidates.pop()

        candidates.append(index)

        if index >= k - 1:
            maxima.append(nums[candidates[0]])

    return maxima
