def parse_command_line(command: str) -> list[str]:
    if not isinstance(command, str):
        raise TypeError("command must be a string")

    whitespace = " \t\n\r\v\f"
    args = []
    current = []
    token_started = False
    quote = None
    escaping = False

    for char in command:
        if quote == "'":
            if char == "'":
                quote = None
            else:
                current.append(char)
            continue

        if quote == '"':
            if escaping:
                current.append(char)
                escaping = False
            elif char == "\\":
                escaping = True
            elif char == '"':
                quote = None
            else:
                current.append(char)
            continue

        if escaping:
            current.append(char)
            escaping = False
            continue

        if char == "\\":
            escaping = True
            token_started = True
        elif char == "'" or char == '"':
            quote = char
            token_started = True
        elif char in whitespace:
            if token_started:
                args.append("".join(current))
                current = []
                token_started = False
        else:
            current.append(char)
            token_started = True

    if escaping:
        raise ValueError("input ends with an unfinished escape")
    if quote is not None:
        raise ValueError("input ends inside a quoted section")

    if token_started:
        args.append("".join(current))

    return args
