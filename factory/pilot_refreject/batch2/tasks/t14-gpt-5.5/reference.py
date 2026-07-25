def parse_query(query: str) -> dict[str, list[str]]:
    if not isinstance(query, str):
        raise TypeError("query must be a string")

    def decode_component(component: str) -> str:
        data = bytearray()
        i = 0

        while i < len(component):
            char = component[i]

            if char == "+":
                data.append(ord(" "))
                i += 1
            elif char == "%":
                if i + 2 >= len(component):
                    raise ValueError("malformed percent escape")
                hex_digits = component[i + 1 : i + 3]
                try:
                    byte_value = int(hex_digits, 16)
                except ValueError as exc:
                    raise ValueError("malformed percent escape") from exc
                data.append(byte_value)
                i += 3
            else:
                data.extend(char.encode("utf-8"))
                i += 1

        try:
            return data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("percent-decoded bytes are not valid UTF-8") from exc

    if query.startswith("?"):
        query = query[1:]

    if query == "":
        return {}

    result: dict[str, list[str]] = {}

    for field in query.split("&"):
        if field == "":
            continue

        if "=" in field:
            raw_key, raw_value = field.split("=", 1)
        else:
            raw_key, raw_value = field, ""

        key = decode_component(raw_key)
        value = decode_component(raw_value)

        if key not in result:
            result[key] = []
        result[key].append(value)

    return result
