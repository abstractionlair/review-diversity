def parse_csv_line(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a str")

    fields = []
    i = 0
    n = len(line)

    if n == 0:
        return [""]

    while True:
        if i < n and line[i] == '"':
            i += 1
            chars = []
            closed = False

            while i < n:
                char = line[i]
                if char == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        chars.append('"')
                        i += 2
                    else:
                        i += 1
                        closed = True
                        break
                else:
                    chars.append(char)
                    i += 1

            if not closed:
                raise ValueError("unterminated quoted field")

            while i < n and line[i] in " \t":
                i += 1

            if i < n and line[i] != ",":
                raise ValueError("invalid character after closing quote")

            fields.append("".join(chars))
        else:
            chars = []
            while i < n and line[i] != ",":
                if line[i] == '"':
                    raise ValueError("quote character in unquoted field")
                chars.append(line[i])
                i += 1

            fields.append("".join(chars))

        if i >= n:
            break

        i += 1

        if i == n:
            fields.append("")
            break

    return fields
