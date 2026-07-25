_UNIT_SECONDS = {
    "seconds": 1,
    "second": 1,
    "sec": 1,
    "s": 1,
    "minutes": 60,
    "minute": 60,
    "min": 60,
    "m": 60,
    "hours": 3600,
    "hour": 3600,
    "h": 3600,
    "days": 86400,
    "day": 86400,
    "d": 86400,
    "weeks": 604800,
    "week": 604800,
    "w": 604800,
}

_UNITS_BY_LENGTH = sorted(_UNIT_SECONDS, key=len, reverse=True)


def parse_duration(text: str) -> int:
    if not isinstance(text, str):
        raise TypeError("text must be a str")

    if text.strip() == "":
        raise ValueError("duration must not be empty")

    total = 0
    i = 0
    n = len(text)

    while True:
        while i < n and text[i].isspace():
            i += 1

        if i == n:
            break

        if not text[i].isdigit():
            raise ValueError("expected quantity")

        quantity_start = i
        while i < n and text[i].isdigit():
            i += 1
        quantity = int(text[quantity_start:i])

        while i < n and text[i].isspace():
            i += 1

        matched_unit = None
        for unit in _UNITS_BY_LENGTH:
            if text.startswith(unit, i):
                matched_unit = unit
                break

        if matched_unit is None:
            raise ValueError("expected valid unit")

        total += quantity * _UNIT_SECONDS[matched_unit]
        i += len(matched_unit)

    return total


__all__ = ["parse_duration"]
