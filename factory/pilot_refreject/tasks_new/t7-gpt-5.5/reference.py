def parse_csv_line(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a str")

    fields = []
    i = 0
    n = len(line)

    while True:
        if i < n and line[i] == '"':
            i += 1
            chars = []

            while True:
                if i >= n:
                    raise ValueError("unterminated quoted field")

                ch = line[i]
                if ch == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        chars.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    chars.append(ch)
                    i += 1

            fields.append("".join(chars))

            if i == n:
                break
            if line[i] == ",":
                i += 1
                if i == n:
                    fields.append("")
                    break
                continue
            raise ValueError("unexpected character after closing quote")

        else:
            chars = []

            while i < n and line[i] != ",":
                if line[i] == '"':
                    raise ValueError("quote in unquoted field")
                chars.append(line[i])
                i += 1

            fields.append("".join(chars))

            if i == n:
                break

            i += 1
            if i == n:
                fields.append("")
                break

    return fields


__all__ = ["parse_csv_line"]
