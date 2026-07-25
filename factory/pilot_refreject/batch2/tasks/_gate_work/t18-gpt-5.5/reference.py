def parse_duration(text: str) -> int:
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    whitespace = " \t\n\r\f\v"
    factors = {
        "d": 86400,
        "h": 3600,
        "m": 60,
        "s": 1,
    }

    total = 0
    i = 0
    n = len(text)
    found_component = False

    while True:
        while i < n and text[i] in whitespace:
            i += 1

        if i == n:
            break

        if not text[i].isdigit():
            raise ValueError("expected a number")

        value = 0
        while i < n and text[i].isdigit():
            value = value * 10 + int(text[i])
            i += 1

        while i < n and text[i] in whitespace:
            i += 1

        if i == n or text[i] not in factors:
            raise ValueError("expected a supported unit")

        total += value * factors[text[i]]
        i += 1
        found_component = True

    if not found_component:
        raise ValueError("duration must contain at least one component")

    return total
