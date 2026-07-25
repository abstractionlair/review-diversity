def parse_csv_line(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a str")

    fields: list[str] = []
    current: list[str] = []
    i = 0
    n = len(line)

    while i < n:
        current.clear()

        if line[i] == '"':
            i += 1
            while True:
                if i >= n:
                    raise ValueError("unterminated quoted field")

                char = line[i]
                if char == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        current.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    current.append(char)
                    i += 1

            if i < n and line[i] != ",":
                raise ValueError("unexpected character after closing quote")

            fields.append("".join(current))
            if i < n and line[i] == ",":
                i += 1
                if i == n:
                    fields.append("")
            continue

        while i < n and line[i] != ",":
            if line[i] == '"':
                raise ValueError("quote inside unquoted field")
            current.append(line[i])
            i += 1

        fields.append("".join(current))

        if i < n and line[i] == ",":
            i += 1
            if i == n:
                fields.append("")

    if n == 0:
        return [""]

    return fields


__all__ = ["parse_csv_line"]
