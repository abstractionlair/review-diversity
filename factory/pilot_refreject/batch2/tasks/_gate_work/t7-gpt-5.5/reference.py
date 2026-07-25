def parse_duration(text: str) -> int:
    if not isinstance(text, str):
        raise TypeError("text must be a str")

    multipliers = {
        "d": 86400,
        "h": 3600,
        "m": 60,
        "s": 1,
    }

    i = 0
    n = len(text)
    total = 0
    saw_component = False

    while True:
        while i < n and text[i].isspace():
            i += 1

        if i >= n:
            break

        if not text[i].isdigit():
            raise ValueError("expected a duration number")

        value = 0
        while i < n and text[i].isdigit():
            value = value * 10 + int(text[i])
            i += 1

        while i < n and text[i].isspace():
            i += 1

        if i >= n or text[i] not in multipliers:
            raise ValueError("expected a valid duration unit")

        total += value * multipliers[text[i]]
        saw_component = True
        i += 1

    if not saw_component:
        raise ValueError("duration must contain at least one component")

    return total


__all__ = ["parse_duration"]
