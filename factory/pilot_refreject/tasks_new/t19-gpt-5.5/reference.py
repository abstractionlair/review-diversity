__all__ = ["parse_duration"]


def parse_duration(text: str) -> int:
    if not isinstance(text, str):
        raise TypeError("text must be a string")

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

    def is_ascii_digit(char: str) -> bool:
        return "0" <= char <= "9"

    index = 0
    length = len(text)
    total = 0
    saw_component = False
    last_unit_order = -1

    while True:
        while index < length and text[index].isspace():
            index += 1

        if index >= length:
            break

        number_start = index
        while index < length and is_ascii_digit(text[index]):
            index += 1

        if index == number_start:
            raise ValueError("expected a non-negative integer component")

        number = int(text[number_start:index])

        while index < length and text[index].isspace():
            index += 1

        if index >= length:
            raise ValueError("duration component is missing a unit")

        unit = text[index]
        if unit not in unit_seconds:
            raise ValueError("unsupported or invalid unit")

        current_order = unit_order[unit]
        if current_order <= last_unit_order:
            raise ValueError("units must be unique and in descending duration order")

        total += number * unit_seconds[unit]
        last_unit_order = current_order
        saw_component = True
        index += 1

    if not saw_component:
        raise ValueError("duration string must contain at least one component")

    return total
