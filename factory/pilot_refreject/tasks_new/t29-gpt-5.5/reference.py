def parse_csv_line(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a str")

    fields = []
    field = []
    i = 0
    n = len(line)
    at_start_of_field = True
    in_quotes = False

    while i < n:
        char = line[i]

        if in_quotes:
            if char == '"':
                if i + 1 < n and line[i + 1] == '"':
                    field.append('"')
                    i += 2
                    continue

                in_quotes = False
                i += 1

                if i < n and line[i] != ",":
                    raise ValueError("invalid character after closing quote")
                continue

            field.append(char)
            i += 1
            continue

        if char == ",":
            fields.append("".join(field))
            field = []
            at_start_of_field = True
            i += 1
            continue

        if char == '"':
            if not at_start_of_field:
                raise ValueError("quote inside unquoted field")
            in_quotes = True
            at_start_of_field = False
            i += 1
            continue

        field.append(char)
        at_start_of_field = False
        i += 1

    if in_quotes:
        raise ValueError("unterminated quoted field")

    fields.append("".join(field))
    return fields


__all__ = ["parse_csv_line"]
