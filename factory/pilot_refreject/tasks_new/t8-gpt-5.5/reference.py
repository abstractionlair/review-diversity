def parse_csv_line(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a str")

    fields = []
    current = []
    i = 0
    n = len(line)
    at_field_start = True
    in_quotes = False

    while i < n:
        char = line[i]

        if in_quotes:
            if char == '"':
                if i + 1 < n and line[i + 1] == '"':
                    current.append('"')
                    i += 2
                    continue

                in_quotes = False
                i += 1

                if i < n and line[i] not in ",":
                    raise ValueError("invalid character after closing quote")
                continue

            current.append(char)
            i += 1
            continue

        if char == ",":
            fields.append("".join(current))
            current = []
            at_field_start = True
            i += 1
        elif char == '"':
            if at_field_start:
                in_quotes = True
                at_field_start = False
                i += 1
            else:
                raise ValueError("quote inside unquoted field")
        else:
            current.append(char)
            at_field_start = False
            i += 1

    if in_quotes:
        raise ValueError("unterminated quoted field")

    fields.append("".join(current))
    return fields
