def _decode_component(component: str) -> str:
    data = bytearray()
    i = 0

    while i < len(component):
        char = component[i]

        if char == "+":
            data.append(ord(" "))
            i += 1
        elif char == "%":
            if i + 2 >= len(component):
                raise ValueError("invalid percent escape")

            hex_digits = component[i + 1 : i + 3]
            try:
                byte = int(hex_digits, 16)
            except ValueError as exc:
                raise ValueError("invalid percent escape") from exc

            data.append(byte)
            i += 3
        else:
            data.extend(char.encode("utf-8"))
            i += 1

    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("invalid utf-8 in percent-decoded data") from exc


def parse_query(query: str) -> dict[str, list[str]]:
    if not isinstance(query, str):
        raise TypeError("query must be a string")

    if query.startswith("?"):
        query = query[1:]

    result: dict[str, list[str]] = {}

    for segment in query.split("&"):
        if segment == "":
            continue

        if "=" in segment:
            raw_name, raw_value = segment.split("=", 1)
        else:
            raw_name, raw_value = segment, ""

        name = _decode_component(raw_name)
        value = _decode_component(raw_value)

        result.setdefault(name, []).append(value)

    return result
