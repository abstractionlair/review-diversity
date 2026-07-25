from __future__ import annotations

__all__ = ["compress_ranges"]


def compress_ranges(numbers: "Iterable[int]") -> str:
    try:
        items = list(numbers)
    except TypeError as exc:
        raise TypeError("numbers must be an iterable of integers") from exc

    for item in items:
        if type(item) is not int:
            raise TypeError("all items must be integers, and booleans are not allowed")

    if not items:
        return ""

    unique_sorted = sorted(set(items))
    parts = []

    run_start = unique_sorted[0]
    previous = unique_sorted[0]

    for value in unique_sorted[1:]:
        if value == previous + 1:
            previous = value
            continue

        _append_run(parts, run_start, previous)
        run_start = value
        previous = value

    _append_run(parts, run_start, previous)
    return ",".join(parts)


def _append_run(parts: list[str], start: int, end: int) -> None:
    length = end - start + 1

    if length == 1:
        parts.append(str(start))
    elif length == 2:
        parts.append(str(start))
        parts.append(str(end))
    else:
        parts.append(f"{start}-{end}")
