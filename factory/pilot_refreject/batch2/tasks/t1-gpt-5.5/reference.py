def parse_csv_line(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a str")

    if "\n" in line or "\r" in line:
        raise ValueError("line must contain exactly one record")

    fields = []
    i = 0
    n = len(line)

    while True:
        if i == n:
            fields.append("")
            break

        if line[i] == '"':
            i += 1
            field_chars = []

            while True:
                if i >= n:
                    raise ValueError("unterminated quoted field")

                char = line[i]

                if char == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        field_chars.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    field_chars.append(char)
                    i += 1

            fields.append("".join(field_chars))

            if i == n:
                break
            if line[i] != ",":
                raise ValueError("characters after closing quote")
            i += 1
            continue

        field_chars = []
        while i < n and line[i] != ",":
            if line[i] == '"':
                raise ValueError("quote inside unquoted field")
            field_chars.append(line[i])
            i += 1

        fields.append("".join(field_chars))

        if i == n:
            break

        i += 1
        if i == n:
            fields.append("")
            break

    return fields


__all__ = ["parse_csv_line"]
