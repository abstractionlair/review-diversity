def parse_query_string(query: str) -> dict[str, list[str]]:
    if not isinstance(query, str):
        raise TypeError("query must be a string")

    if query.startswith("?"):
        query = query[1:]

    if query == "":
        return {}

    def decode_component(component: str) -> str:
        decoded_bytes = bytearray()
        hexdigits = "0123456789abcdefABCDEF"
        i = 0

        while i < len(component):
            char = component[i]

            if char == "%":
                if (
                    i + 2 >= len(component)
                    or component[i + 1] not in hexdigits
                    or component[i + 2] not in hexdigits
                ):
                    raise ValueError("invalid percent escape")
                decoded_bytes.append(int(component[i + 1 : i + 3], 16))
                i += 3
            elif char == "+":
                decoded_bytes.append(ord(" "))
                i += 1
            else:
                decoded_bytes.extend(char.encode("utf-8"))
                i += 1

        try:
            return decoded_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("percent escapes are not valid UTF-8") from exc

    parsed: dict[str, list[str]] = {}

    for segment in query.split("&"):
        if segment == "":
            continue

        if "=" in segment:
            key_part, value_part = segment.split("=", 1)
        else:
            key_part, value_part = segment, ""

        key = decode_component(key_part)
        value = decode_component(value_part)
        parsed.setdefault(key, []).append(value)

    return parsed
