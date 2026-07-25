def max_value_schedule(intervals: list[tuple[int, int, int]]) -> int:
    checked = []
    for start, end, value in intervals:
        if start >= end:
            raise ValueError("interval start must be less than end")
        checked.append((start, end, value))

    if not checked:
        return 0

    jobs = sorted(checked, key=lambda item: (item[1], item[0], item[2]))
    dp = [0] * (len(jobs) + 1)

    for i, (start, _end, value) in enumerate(jobs, start=1):
        j = i - 1
        while j > 0 and jobs[j - 1][1] > start:
            j -= 1

        take = dp[j] + value
        skip = dp[i - 1]
        dp[i] = take if take > skip else skip

    return dp[-1]
