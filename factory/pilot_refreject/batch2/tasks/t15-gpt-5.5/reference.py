__all__ = ["parse_csv_line"]


def parse_csv_line(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a str")

    if line == "":
        return [""]

    fields: list[str] = []
    i = 0
    n = len(line)

    while i < n:
        if line[i] == '"':
            i += 1
            chars: list[str] = []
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

            if i < n and line[i] != ",":
                raise ValueError("characters after closing quote")

            fields.append("".join(chars))

        else:
            start = i
            while i < n and line[i] != ",":
                if line[i] == '"':
                    raise ValueError("quote inside unquoted field")
                i += 1

            fields.append(line[start:i])

        if i < n:
            # The only valid separator position here is a comma.
            i += 1
            if i == n:
                fields.append("")
                break

    return fields
