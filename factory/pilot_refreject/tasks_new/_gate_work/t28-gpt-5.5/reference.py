def earliest_common_slot(calendars, duration):
    if type(duration) is not int or duration < 1 or duration > 1440:
        raise ValueError("duration must be an integer from 1 through 1440")

    normalized_calendars = []

    for calendar in calendars:
        intervals = []

        for interval in calendar:
            if not isinstance(interval, (tuple, list)) or len(interval) != 2:
                raise ValueError("each interval must contain exactly two values")

            start, end = interval

            if type(start) is not int or type(end) is not int:
                raise ValueError("interval endpoints must be integers")

            if not (0 <= start < end <= 1440):
                raise ValueError("interval must satisfy 0 <= start < end <= 1440")

            intervals.append((start, end))

        intervals.sort()

        merged = []
        for start, end in intervals:
            if not merged or start > merged[-1][1]:
                merged.append([start, end])
            else:
                if end > merged[-1][1]:
                    merged[-1][1] = end

        normalized_calendars.append([(start, end) for start, end in merged])

    if not normalized_calendars:
        return (0, duration)

    possible = [(0, 1440)]

    for free_slots in normalized_calendars:
        if not free_slots:
            return None

        intersections = []
        i = 0
        j = 0

        while i < len(possible) and j < len(free_slots):
            start = max(possible[i][0], free_slots[j][0])
            end = min(possible[i][1], free_slots[j][1])

            if end - start >= duration:
                intersections.append((start, end))

            if possible[i][1] < free_slots[j][1]:
                i += 1
            else:
                j += 1

        possible = intersections

        if not possible:
            return None

    start = possible[0][0]
    return (start, start + duration)
