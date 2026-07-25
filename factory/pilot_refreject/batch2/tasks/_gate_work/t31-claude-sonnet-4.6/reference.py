import re


def rle_encode(s: str) -> str:
    """Encode a string using run-length encoding.

    Each run of consecutive identical characters is encoded as
    '<count><char>', where count is always written explicitly (even for 1).
    """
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

    result.append(f"{count}{current_char}")
    return "".join(result)


def rle_decode(s: str) -> str:
    """Decode a run-length encoded string.

    The encoded string must consist of alternating integer counts and
    characters: '<count><char><count><char>...'. Counts may be multi-digit.

    Raises ValueError if the encoded string is malformed.
    """
    if not s:
        return ""

    # Validate: must start with a digit
    if not s[0].isdigit():
        raise ValueError(
            f"Invalid RLE encoded string: expected a digit at position 0, got {s[0]!r}"
        )

    result = []
    i = 0
    n = len(s)

    while i < n:
        # Read digits for the count
        if not s[i].isdigit():
            raise ValueError(
                f"Invalid RLE encoded string: expected a digit at position {i}, got {s[i]!r}"
            )

        j = i
        while j < n and s[j].isdigit():
            j += 1

        # j now points to the character after the digits
        if j >= n:
            raise ValueError(
                f"Invalid RLE encoded string: count at position {i} has no following character"
            )

        count = int(s[i:j])
        char = s[j]
        result.append(char * count)
        i = j + 1

    return "".join(result)
