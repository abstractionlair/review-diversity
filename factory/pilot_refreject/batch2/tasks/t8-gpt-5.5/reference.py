__all__ = ["parse_csv_line"]


def parse_csv_line(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a str")

    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single physical line")

    fields: list[str] = []
    i = 0
    n = len(line)

    while True:
        if i == n:
            fields.append("")
            break

        if line[i] == '"':
            i += 1
            chars: list[str] = []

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
            if line[i] != ",":
                raise ValueError("invalid character after closing quote")

            i += 1
            continue

        chars = []
        while i < n and line[i] != ",":
            if line[i] == '"':
                raise ValueError("quote inside unquoted field")
            chars.append(line[i])
            i += 1

        fields.append("".join(chars))

        if i == n:
            break

        i += 1

    return fields
