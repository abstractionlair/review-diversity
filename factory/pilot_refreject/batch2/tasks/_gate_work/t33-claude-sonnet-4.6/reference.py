import re


def rle_encode(s: str) -> str:
    """Encode a string using run-length encoding."""
    if not s:
        return ""

    result = []
    current_char = s[0]
    count = 1

    for ch in s[1:]:
        if ch == current_char:
            count += 1
        else:
            result.append(f"{count}{current_char}")
            current_char = ch
            count = 1

    # Don't forget the last group
    result.append(f"{count}{current_char}")

    return "".join(result)


def rle_decode(s: str) -> str:
    """Decode a run-length encoded string."""
    if not s:
        return ""

    result = []
    i = 0
    n = len(s)

    while i < n:
        # Must start with a digit
        if not s[i].isdigit():
            raise ValueError(f"invalid encoded string: expected digit at position {i}, got {s[i]!r}")

        # Collect all consecutive digits
        j = i
        while j < n and s[j].isdigit():
            j += 1

        # After digits there must be a non-digit character
        if j >= n:
            raise ValueError(f"invalid encoded string: digits at position {i} not followed by a character")

        count = int(s[i:j])
        char = s[j]

        result.append(char * count)
        i = j + 1

    return "".join(result)
