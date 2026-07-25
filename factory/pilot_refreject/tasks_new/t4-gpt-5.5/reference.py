def longest_balanced_span(events: list[str]) -> tuple[int, int] | None:
    first_seen_boundary = {0: 0}
    balance = 0

    best_start = None
    best_end = None
    best_length = 0

    for index, event in enumerate(events):
        if event == "A":
            balance += 1
        elif event == "B":
            balance -= 1
        else:
            raise ValueError("events must contain only 'A' and 'B'")

        boundary = index + 1

        if balance in first_seen_boundary:
            start = first_seen_boundary[balance]
            length = boundary - start

            if (
                length > best_length
                or (
                    length == best_length
                    and best_start is not None
                    and start < best_start
                )
            ):
                best_start = start
                best_end = boundary
                best_length = length
        else:
            first_seen_boundary[balance] = boundary

    if best_start is None:
        return None

    return best_start, best_end


__all__ = ["longest_balanced_span"]
