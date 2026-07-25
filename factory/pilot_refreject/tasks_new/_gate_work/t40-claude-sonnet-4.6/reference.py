def rle_encode(s: str) -> str:
    """Encode a string using run-length encoding."""
    if not s:
        return ""

    result = []
    count = 1
    current = s[0]

    for i in range(1, len(s)):
        if s[i] == current:
            count += 1
        else:
            result.append(str(count) + current)
            current = s[i]
            count = 1

    # Don't forget the last run
    result.append(str(count) + current)

    return "".join(result)


def rle_decode(s: str) -> str:
    """Decode a run-length encoded string."""
    if not s:
        return ""

    result = []
    i = 0

    while i < len(s):
        # Collect digits
        j = i
        while j < len(s) and s[j].isdigit():
            j += 1

        # s[i:j] is the count, s[j] is the character
        count = int(s[i:j])
        char = s[j]
        result.append(char * count)

        i = j + 1

    return "".join(result)
