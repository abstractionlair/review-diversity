def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    items = [(start, end) for start, end in intervals]

    while True:
        combined = False
        i = 0

        while i < len(items) and not combined:
            start1, end1 = items[i]
            j = 0

            while j < len(items):
                if i != j:
                    start2, end2 = items[j]

                    if end1 >= start2 and end2 >= start1:
                        new_start = start1 if start1 < start2 else start2
                        new_end = end1 if end1 > end2 else end2
                        items[i] = (new_start, new_end)
                        items.pop(j)
                        combined = True
                        break

                j += 1

            i += 1

        if not combined:
            break

    items.sort(key=lambda interval: (interval[0], interval[1]))
    return items
