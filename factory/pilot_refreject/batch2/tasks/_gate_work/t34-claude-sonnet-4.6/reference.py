def rle_encode(s: str) -> str:
    """Run-length encode a string.

    Runs of length 1 are written without a count prefix.
    Runs of length > 1 are written as '<count><char>'.
    Raises TypeError if s is not a str.
    """
    if not isinstance(s, str):
        raise TypeError(f"Expected str, got {type(s).__name__!r}")

    if not s:
        return ""

    result = []
    count = 1

    for i in range(1, len(s)):
        if s[i] == s[i - 1]:
            count += 1
        else:
            if count > 1:
                result.append(str(count))
            result.append(s[i - 1])
            count = 1

    # Flush the last run
    if count > 1:
        result.append(str(count))
    result.append(s[-1])

    return "".join(result)


def rle_decode(s: str) -> str:
    """Run-length decode a string.

    Each token is an optional integer count followed by a character.
    If no count precedes a character, the count defaults to 1.
    Raises TypeError if s is not a str.
    """
    if not isinstance(s, str):
        raise TypeError(f"Expected str, got {type(s).__name__!r}")

    if not s:
        return ""

    result = []
    i = 0

    while i < len(s):
        # Collect digits for the count
        count_str = []
        while i < len(s) and s[i].isdigit():
            count_str.append(s[i])
            i += 1

        if i >= len(s):
            # Trailing digits with no following character — treat each digit
            # as a character with count 1 (this handles encoded digit data)
            for d in count_str:
                result.append(d)
            break

        # The next character is the data character
        char = s[i]
        i += 1

        count = int("".join(count_str)) if count_str else 1
        result.append(char * count)

    return "".join(result)
