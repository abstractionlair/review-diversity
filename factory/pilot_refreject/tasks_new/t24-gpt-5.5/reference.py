def parse_duration(text: str) -> int:
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    unit_seconds = {
        "d": 86400,
        "h": 3600,
        "m": 60,
        "s": 1,
    }

    if text.strip() == "":
        raise ValueError("duration must contain at least one component")

    total = 0
    seen_units = set()
    index = 0
    length = len(text)

    while index < length:
        while index < length and text[index].isspace():
            index += 1

        if index == length:
            break

        number_start = index
        while index < length and "0" <= text[index] <= "9":
            index += 1

        if index == number_start:
            raise ValueError("component must start with a number")

        number_text = text[number_start:index]

        while index < length and text[index].isspace():
            index += 1

        if index == length:
            raise ValueError("component is missing a unit")

        unit = text[index]
        if unit not in unit_seconds:
            raise ValueError("invalid unit")

        if unit in seen_units:
            raise ValueError("duplicate unit")

        seen_units.add(unit)
        total += int(number_text) * unit_seconds[unit]
        index += 1

    return total


__all__ = ["parse_duration"]
