from bisect import bisect_right


def max_value_schedule(intervals: list[tuple[int, int, int]]) -> int:
    checked = []
    for start, end, value in intervals:
        if start >= end:
            raise ValueError("interval start must be less than end")
        checked.append((start, end, value))

    if not checked:
        return 0

    jobs = sorted(checked, key=lambda item: (item[1], item[0], item[2]))
    ends = [end for _, end, _ in jobs]

    dp = [0] * (len(jobs) + 1)

    for i, (start, _end, value) in enumerate(jobs, start=1):
        compatible_count = bisect_right(ends, start, 0, i - 1)
        take = dp[compatible_count] + value
        skip = dp[i - 1]
        dp[i] = take if take > skip else skip

    return dp[-1]
