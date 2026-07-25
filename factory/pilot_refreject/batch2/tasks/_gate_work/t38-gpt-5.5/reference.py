__all__ = ["parse_csv_line"]


def parse_csv_line(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a string")

    fields: list[str] = []
    i = 0
    n = len(line)

    while True:
        field_chars: list[str] = []

        if i < n and line[i] == '"':
            i += 1
            closed = False

            while i < n:
                char = line[i]

                if char == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        field_chars.append('"')
                        i += 2
                    else:
                        i += 1
                        closed = True
                        break
                else:
                    field_chars.append(char)
                    i += 1

            if not closed:
                raise ValueError("unclosed quoted field")

            if i < n and line[i] != ",":
                raise ValueError("unexpected character after closing quote")

            fields.append("".join(field_chars))

            if i == n:
                return fields

            i += 1
            if i == n:
                fields.append("")
                return fields

        else:
            while i < n and line[i] != ",":
                if line[i] == '"':
                    raise ValueError("quote inside unquoted field")
                field_chars.append(line[i])
                i += 1

            fields.append("".join(field_chars))

            if i == n:
                return fields

            i += 1
            if i == n:
                fields.append("")
                return fields
