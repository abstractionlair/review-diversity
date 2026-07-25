__all__ = ["parse_query_string"]


def parse_query_string(query: str) -> dict[str, list[str]]:
    if not isinstance(query, str):
        raise TypeError("query must be a str")

    if query.startswith("?"):
        query = query[1:]

    if query == "":
        return {}

    result: dict[str, list[str]] = {}

    for field in query.split("&"):
        if field == "":
            continue

        if "=" in field:
            raw_name, raw_value = field.split("=", 1)
        else:
            raw_name, raw_value = field, ""

        name = _decode_component(raw_name)
        value = _decode_component(raw_value)

        result.setdefault(name, []).append(value)

    return result


def _decode_component(component: str) -> str:
    decoded_bytes = bytearray()
    i = 0

    while i < len(component):
        char = component[i]

        if char == "+":
            decoded_bytes.append(ord(" "))
            i += 1
        elif char == "%":
            if i + 2 >= len(component):
                raise ValueError("incomplete percent escape")

            hex_digits = component[i + 1 : i + 3]
            try:
                decoded_bytes.append(int(hex_digits, 16))
            except ValueError as exc:
                raise ValueError("invalid percent escape") from exc

            i += 3
        else:
            decoded_bytes.extend(char.encode("utf-8"))
            i += 1

    try:
        return decoded_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("percent-decoded bytes are not valid UTF-8") from exc
