import re


def rle_encode(s: str) -> str:
    """Encode a string using run-length encoding."""
    if not s:
        return ""

    result = []
    current_char = s[0]
    count = 1

    for char in s[1:]:
        if char == current_char:
            count += 1
        else:
            result.append(str(count) + current_char)
            current_char = char
            count = 1

    # Don't forget the last run
    result.append(str(count) + current_char)

    return "".join(result)


def rle_decode(s: str) -> str:
    """Decode a run-length encoded string."""
    if not s:
        return ""

    # Validate and parse: must be one or more groups of (digits)(single char)
    # We use a regex to match the entire string
    pattern = re.compile(r'^(\d+)([\s\S])$')
    full_pattern = re.compile(r'^(\d+[\s\S])+$')

    if not full_pattern.match(s):
        raise ValueError(f"Malformed RLE string: {s!r}")

    # Parse groups
    group_pattern = re.compile(r'(\d+)([\s\S])')
    result = []
    pos = 0
    while pos < len(s):
        m = group_pattern.match(s, pos)
        if m is None:
            raise ValueError(f"Malformed RLE string at position {pos}: {s!r}")
        count = int(m.group(1))
        char = m.group(2)
        result.append(char * count)
        pos = m.end()

    return "".join(result)
