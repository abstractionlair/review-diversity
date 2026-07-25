def parse_duration(text: str) -> int:
    if not isinstance(text, str):
        raise TypeError("text must be a str")

    if text.strip() == "":
        raise ValueError("duration must contain at least one component")

    unit_seconds = {
        "d": 86400,
        "h": 3600,
        "m": 60,
        "s": 1,
    }
    unit_order = {
        "d": 0,
        "h": 1,
        "m": 2,
        "s": 3,
    }

    total = 0
    seen_units = set()
    last_order = -1
    index = 0
    length = len(text)
    parsed_component = False

    while index < length:
        while index < length and text[index].isspace():
            index += 1

        if index == length:
            break

        number_start = index
        while index < length and text[index].isdigit():
            index += 1

        if number_start == index:
            raise ValueError("expected an unsigned decimal integer")

        if index == length:
            raise ValueError("missing unit")

        unit = text[index]
        if unit not in unit_seconds:
            raise ValueError("invalid unit")

        if unit in seen_units:
            raise ValueError("duplicate unit")

        order = unit_order[unit]
        if order <= last_order:
            raise ValueError("units are out of order")

        amount = int(text[number_start:index])
        total += amount * unit_seconds[unit]

        seen_units.add(unit)
        last_order = order
        parsed_component = True
        index += 1

    if not parsed_component:
        raise ValueError("duration must contain at least one component")

    return total


__all__ = ["parse_duration"]
