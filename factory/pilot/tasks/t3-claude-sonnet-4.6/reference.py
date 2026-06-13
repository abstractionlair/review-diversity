import re


def rle_encode(s: str) -> str:
    """Encode a string using run-length encoding.

    Each run of consecutive identical characters is replaced by
    the count followed by the character. Count is always written,
    even for runs of length 1.

    Args:
        s: The input string (must not contain digit characters for
           round-trip fidelity, but encoding itself works on any string).

    Returns:
        The RLE-encoded string, or "" if s is empty.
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

    Each token is a positive integer (one or more digits) followed by
    a single character. Tokens appear consecutively with no separators.

    Args:
        s: The RLE-encoded string.

    Returns:
        The decoded original string, or "" if s is empty.

    Raises:
        ValueError: If the string is malformed — starts with a non-digit,
                    contains a count of 0, or ends with digits and no
                    following character.
    """
    if not s:
        return ""

    # Validate: must start with a digit
    if not s[0].isdigit():
        raise ValueError(
            f"Invalid RLE string: expected digit at position 0, got {s[0]!r}"
        )

    # Parse tokens: each token is one-or-more digits followed by exactly one character
    tokens = re.findall(r'(\d+)(.)', s)

    # Check that the entire string was consumed by valid tokens
    reconstructed = "".join(count + char for count, char in tokens)
    if reconstructed != s:
        raise ValueError(
            f"Invalid RLE string: could not fully parse {s!r}"
        )

    result = []
    for count_str, char in tokens:
        count = int(count_str)
        if count == 0:
            raise ValueError(
                f"Invalid RLE string: count of 0 is not allowed (token: {count_str!r}{char!r})"
            )
        result.append(char * count)

    return "".join(result)
