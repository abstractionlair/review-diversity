__all__ = ["expand_cron_field"]


def expand_cron_field(field: str, min_value: int, max_value: int, names: dict[str, int] | None = None) -> list[int]:
    if not isinstance(field, str):
        raise TypeError("field must be a string")

    if type(min_value) is not int or type(max_value) is not int:
        raise TypeError("min_value and max_value must be integers")

    if min_value > max_value:
        raise ValueError("min_value must be less than or equal to max_value")

    name_map: dict[str, int] = {}
    if names is not None:
        if not isinstance(names, dict):
            raise TypeError("names must be a dict or None")

        for key, value in names.items():
            if not isinstance(key, str):
                raise TypeError("all name keys must be strings")
            if type(value) is not int:
                raise TypeError("all name values must be integers")
            if value < min_value or value > max_value:
                raise ValueError("name values must be within bounds")
            name_map[key.lower()] = value

    stripped_field = field.strip()
    if not stripped_field:
        raise ValueError("field must not be empty")

    selected: set[int] = set()

    for raw_item in stripped_field.split(","):
        item = raw_item.strip()
        if not item:
            raise ValueError("empty comma-separated item")

        values = _expand_item(item, min_value, max_value, name_map)
        selected.update(values)

    return sorted(selected)


def _expand_item(item: str, min_value: int, max_value: int, name_map: dict[str, int]) -> list[int]:
    if item.count("/") > 1:
        raise ValueError("too many step separators")

    if "/" in item:
        base, step_text = item.split("/", 1)
        step_text = step_text.strip()
        if not step_text.isdigit():
            raise ValueError("step must be a positive integer")
        step = int(step_text)
        if step <= 0:
            raise ValueError("step must be greater than zero")
    else:
        base = item
        step = 1

    base = base.strip()
    if not base:
        raise ValueError("missing item before step")

    if base == "*":
        start = min_value
        end = max_value
    elif "-" in base:
        if base.count("-") != 1:
            raise ValueError("malformed range")

        start_text, end_text = base.split("-", 1)
        start = _parse_value(start_text, min_value, max_value, name_map)
        end = _parse_value(end_text, min_value, max_value, name_map)

        if start > end:
            raise ValueError("range start must be less than or equal to range end")
    else:
        start = _parse_value(base, min_value, max_value, name_map)
        end = start

    return list(range(start, end + 1, step))


def _parse_value(token: str, min_value: int, max_value: int, name_map: dict[str, int]) -> int:
    token = token.strip()
    if not token:
        raise ValueError("missing value")

    if token.isdigit():
        value = int(token)
    else:
        key = token.lower()
        if key not in name_map:
            raise ValueError(f"unknown name: {token}")
        value = name_map[key]

    if value < min_value or value > max_value:
        raise ValueError("value outside allowed bounds")

    return value
