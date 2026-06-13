__all__ = ["split_record"]


def split_record(line: str, delimiter: str = ",") -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a str")
    if not isinstance(delimiter, str):
        raise TypeError("delimiter must be a str")
    if len(delimiter) != 1:
        raise ValueError("delimiter must be exactly one character")
    if delimiter in {'"', "\n", "\r"}:
        raise ValueError("delimiter must not be quote, newline, or carriage return")
    if "\n" in line or "\r" in line:
        raise ValueError("line must not contain newline or carriage return")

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

            while i < n:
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
            else:
                raise ValueError("unterminated quoted field")

            if i == n:
                fields.append("".join(chars))
                break

            if line[i] != delimiter:
                raise ValueError("unexpected character after closing quote")

            fields.append("".join(chars))
            i += 1
            continue

        chars = []
        while i < n and line[i] != delimiter:
            if line[i] == '"':
                raise ValueError("quote inside unquoted field")
            chars.append(line[i])
            i += 1

        fields.append("".join(chars))

        if i == n:
            break

        i += 1
