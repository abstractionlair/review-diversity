def parse_csv_line(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a str")

    fields = []
    field = []
    i = 0
    in_quotes = False
    after_closing_quote = False

    while i < len(line):
        char = line[i]

        if in_quotes:
            if char == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    field.append('"')
                    i += 2
                else:
                    in_quotes = False
                    after_closing_quote = True
                    i += 1
            else:
                field.append(char)
                i += 1
            continue

        if after_closing_quote:
            if char == ",":
                fields.append("".join(field))
                field = []
                after_closing_quote = False
                i += 1
            else:
                raise ValueError("unexpected character after closing quote")
            continue

        if char == ",":
            fields.append("".join(field))
            field = []
            i += 1
        elif char == '"':
            if field:
                raise ValueError("quote inside unquoted field")
            in_quotes = True
            i += 1
        else:
            field.append(char)
            i += 1

    if in_quotes:
        raise ValueError("unterminated quoted field")

    fields.append("".join(field))
    return fields
