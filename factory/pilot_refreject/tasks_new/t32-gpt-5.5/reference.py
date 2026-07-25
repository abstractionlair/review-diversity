def parse_csv_line(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a string")

    if "\n" in line or "\r" in line:
        raise ValueError("line must not contain record separator characters")

    fields = []
    field = []
    i = 0
    n = len(line)

    while i < n:
        field.clear()

        if line[i] == '"':
            i += 1

            while True:
                if i >= n:
                    raise ValueError("unterminated quoted field")

                char = line[i]

                if char == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        field.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    field.append(char)
                    i += 1

            if i < n:
                if line[i] != ",":
                    raise ValueError("unexpected character after closing quote")
                fields.append("".join(field))
                i += 1
            else:
                fields.append("".join(field))

        else:
            while i < n and line[i] != ",":
                if line[i] == '"':
                    raise ValueError("quote inside unquoted field")
                field.append(line[i])
                i += 1

            fields.append("".join(field))

            if i < n and line[i] == ",":
                i += 1

    if n == 0 or line.endswith(","):
        fields.append("")

    return fields
