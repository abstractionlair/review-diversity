_HEX_DIGITS = set("0123456789abcdefABCDEF")


def parse_query_string(query: str) -> dict[str, list[str]]:
    if not isinstance(query, str):
        raise TypeError("query must be a str")

    if query.startswith("?"):
        query = query[1:]

    result: dict[str, list[str]] = {}

    for field in _split_fields(query):
        if not field:
            continue

        if "=" in field:
            raw_key, raw_value = field.split("=", 1)
        else:
            raw_key, raw_value = field, ""

        key = _decode_component(raw_key)
        value = _decode_component(raw_value)

        result.setdefault(key, []).append(value)

    return result


def _split_fields(query: str) -> list[str]:
    fields = []
    start = 0

    for index, character in enumerate(query):
        if character in "&;":
            fields.append(query[start:index])
            start = index + 1

    fields.append(query[start:])
    return fields


def _decode_component(component: str) -> str:
    output: list[str] = []
    pending_bytes = bytearray()
    index = 0

    def flush_pending_bytes() -> None:
        if pending_bytes:
            try:
                output.append(pending_bytes.decode("utf-8"))
            except UnicodeDecodeError as exc:
                raise ValueError("percent-escaped bytes are not valid UTF-8") from exc
            pending_bytes.clear()

    while index < len(component):
        character = component[index]

        if character == "+":
            flush_pending_bytes()
            output.append(" ")
            index += 1
        elif character == "%":
            if index + 2 >= len(component):
                raise ValueError("invalid percent escape")
            hex_pair = component[index + 1:index + 3]
            if any(char not in _HEX_DIGITS for char in hex_pair):
                raise ValueError("invalid percent escape")
            pending_bytes.append(int(hex_pair, 16))
            index += 3
        else:
            flush_pending_bytes()
            output.append(character)
            index += 1

    flush_pending_bytes()
    return "".join(output)


__all__ = ["parse_query_string"]
