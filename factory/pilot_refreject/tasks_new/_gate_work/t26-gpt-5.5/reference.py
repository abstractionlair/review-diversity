__all__ = ["parse_query"]


_HEX_DIGITS = set("0123456789abcdefABCDEF")


def _decode_component(component: str) -> str:
    output = bytearray()
    i = 0

    while i < len(component):
        char = component[i]

        if char == "+":
            output.append(ord(" "))
            i += 1
        elif char == "%":
            if i + 2 >= len(component):
                raise ValueError("malformed percent escape")
            hex_part = component[i + 1 : i + 3]
            if any(c not in _HEX_DIGITS for c in hex_part):
                raise ValueError("malformed percent escape")
            output.append(int(hex_part, 16))
            i += 3
        else:
            output.extend(char.encode("utf-8"))
            i += 1

    return output.decode("utf-8")


def parse_query(query: str) -> dict[str, list[str]]:
    if not isinstance(query, str):
        raise TypeError("query must be a str")

    if query.startswith("?"):
        query = query[1:]

    if query == "":
        return {}

    parsed: dict[str, list[str]] = {}

    for segment in query.split("&"):
        if segment == "":
            continue

        if "=" in segment:
            raw_key, raw_value = segment.split("=", 1)
        else:
            raw_key, raw_value = segment, ""

        key = _decode_component(raw_key)
        value = _decode_component(raw_value)

        if key not in parsed:
            parsed[key] = []
        parsed[key].append(value)

    return parsed
