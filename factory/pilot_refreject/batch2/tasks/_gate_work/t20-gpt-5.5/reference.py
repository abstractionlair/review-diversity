def parse_csv_line(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a str")

    fields = []
    i = 0
    n = len(line)

    while True:
        if i >= n:
            fields.append("")
            break

        if line[i] == '"':
            i += 1
            chars = []

            while True:
                if i >= n:
                    raise ValueError("unterminated quoted field")

                char = line[i]

                if char == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        chars.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    chars.append(char)
                    i += 1

            if i == n:
                fields.append("".join(chars))
                break

            if line[i] != ",":
                raise ValueError("unexpected character after closing quote")

            fields.append("".join(chars))
            i += 1

            if i == n:
                fields.append("")
                break
        else:
            start = i
            while i < n and line[i] != ",":
                if line[i] == '"':
                    raise ValueError("quote in unquoted field")
                i += 1

            fields.append(line[start:i])

            if i == n:
                break

            i += 1
            if i == n:
                fields.append("")
                break

    return fields


__all__ = ["parse_csv_line"]
