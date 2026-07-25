def find_all_occurrences(text: str, pattern: str) -> list[int]:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    if not isinstance(pattern, str):
        raise TypeError("pattern must be a str")
    if pattern == "":
        raise ValueError("pattern must not be empty")

    n = len(text)
    m = len(pattern)

    if m > n:
        return []

    lps = _build_lps(pattern)
    matches = []

    i = 0
    j = 0

    while i < n:
        if text[i] == pattern[j]:
            i += 1
            j += 1

            if j == m:
                matches.append(i - m)
                j = lps[j - 1]
        else:
            if j:
                j = lps[j - 1]
            else:
                i += 1

    return matches


def _build_lps(pattern: str) -> list[int]:
    lps = [0] * len(pattern)
    length = 0
    i = 1

    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        elif length:
            length = lps[length - 1]
        else:
            lps[i] = 0
            i += 1

    return lps
