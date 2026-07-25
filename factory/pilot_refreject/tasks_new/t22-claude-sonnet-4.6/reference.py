def rle_encode(s: str) -> str:
    """Encode a string using run-length encoding.

    Runs of length 1 are represented without a numeric prefix.
    Runs of length > 1 are represented as <count><char>.
    """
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
    """Decode a run-length encoded string.

    A sequence of digits immediately before a character indicates the repeat count.
    A character with no preceding digits appears exactly once.
    """
    if not s:
        return ""

    result = []
    count_str = []

    for ch in s:
        if ch.isdigit():
            count_str.append(ch)
        else:
            count = int("".join(count_str)) if count_str else 1
            result.append(ch * count)
            count_str = []

    return "".join(result)
