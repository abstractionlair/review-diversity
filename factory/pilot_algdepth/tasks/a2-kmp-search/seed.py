def find_all_occurrences(text: str, pattern: str) -> list[int]:
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    if not isinstance(pattern, str):
        raise TypeError("pattern must be a str")
    if pattern == "":
        raise ValueError("pattern must not be empty")

    n = len(text)
    m = len(pattern)
    result = []

    if m > n:
        return result

    for start in range(n - m + 1):
        matched = True
        for offset in range(m):
            if text[start + offset] != pattern[offset]:
                matched = False
                break
        if matched:
            result.append(start)

    return result
