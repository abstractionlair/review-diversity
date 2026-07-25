def parse_csv_line(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a string")

    fields = []
    field = []
    state = "start"
    i = 0

    while i < len(line):
        char = line[i]

        if state == "start":
            if char == ",":
                fields.append("")
            elif char == '"':
                state = "quoted"
            else:
                field.append(char)
                state = "unquoted"

        elif state == "unquoted":
            if char == ",":
                fields.append("".join(field))
                field = []
                state = "start"
            elif char == '"':
                raise ValueError("double quote inside unquoted field")
            else:
                field.append(char)

        elif state == "quoted":
            if char == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    field.append('"')
                    i += 1
                else:
                    state = "after_quote"
            else:
                field.append(char)

        elif state == "after_quote":
            if char == ",":
                fields.append("".join(field))
                field = []
                state = "start"
            else:
                raise ValueError("unexpected character after closing quote")

        i += 1

    if state == "quoted":
        raise ValueError("unterminated quoted field")

    if state == "start":
        fields.append("")
    else:
        fields.append("".join(field))

    return fields
