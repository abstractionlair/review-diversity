def parse_csv_line(line: str) -> list[str]:
    if not isinstance(line, str):
        raise TypeError("line must be a string")

    fields = []
    field_chars = []
    in_quotes = False
    after_closing_quote = False
    at_field_start = True

    def finish_field():
        nonlocal field_chars, after_closing_quote, at_field_start
        fields.append("".join(field_chars))
        field_chars = []
        after_closing_quote = False
        at_field_start = True

    for ch in line:
        if in_quotes:
            if ch == '"':
                in_quotes = False
                after_closing_quote = True
            else:
                field_chars.append(ch)
            continue

        if after_closing_quote:
            if ch == '"':
                field_chars.append('"')
                in_quotes = True
                after_closing_quote = False
            elif ch == ",":
                finish_field()
            else:
                raise ValueError("unexpected character after closing quote")
            continue

        if ch == ",":
            finish_field()
        elif ch == '"':
            if at_field_start:
                in_quotes = True
                at_field_start = False
            else:
                raise ValueError("quote inside unquoted field")
        else:
            field_chars.append(ch)
            at_field_start = False

    if in_quotes:
        raise ValueError("unclosed quoted field")

    fields.append("".join(field_chars))
    return fields


__all__ = ["parse_csv_line"]
