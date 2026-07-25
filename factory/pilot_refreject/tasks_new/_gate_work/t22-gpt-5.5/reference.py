def split_quoted_csv(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a str")

    fields = []
    current = []
    in_quotes = False
    quoted_field = False
    i = 0

    while i < len(line):
        char = line[i]

        if in_quotes:
            if char == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    current.append('"')
                    i += 2
                else:
                    in_quotes = False
                    i += 1
            else:
                current.append(char)
                i += 1
            continue

        if quoted_field:
            if char == ",":
                fields.append("".join(current))
                current = []
                quoted_field = False
                i += 1
            else:
                raise ValueError("non-comma character after closing quote")
            continue

        if char == ",":
            fields.append("".join(current))
            current = []
            i += 1
        elif char == '"':
            if current:
                raise ValueError("quote inside unquoted field")
            in_quotes = True
            quoted_field = True
            i += 1
        else:
            current.append(char)
            i += 1

    if in_quotes:
        raise ValueError("unterminated quoted field")

    fields.append("".join(current))
    return fields
