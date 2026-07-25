import re

__all__ = ["parse_duration"]

_COMPONENT_RE = re.compile(r"\s*([0-9]+)([dhms])")
_UNIT_SECONDS = {
    "d": 86400,
    "h": 3600,
    "m": 60,
    "s": 1,
}
_UNIT_ORDER = {
    "d": 0,
    "h": 1,
    "m": 2,
    "s": 3,
}


def parse_duration(text: str) -> int:
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    position = 0
    total = 0
    seen_units = set()
    last_order = -1
    component_count = 0
    length = len(text)

    while position < length:
        match = _COMPONENT_RE.match(text, position)
        if match is None:
            if text[position:].strip() == "":
                break
            raise ValueError("invalid duration format")

        number_text, unit = match.groups()
        order = _UNIT_ORDER[unit]

        if unit in seen_units:
            raise ValueError("duplicate duration unit")
        if order <= last_order:
            raise ValueError("duration units must be in descending order")

        seen_units.add(unit)
        last_order = order
        total += int(number_text) * _UNIT_SECONDS[unit]
        component_count += 1
        position = match.end()

    if component_count == 0:
        raise ValueError("duration must contain at least one component")

    if text[position:].strip() != "":
        raise ValueError("invalid trailing content")

    return total
