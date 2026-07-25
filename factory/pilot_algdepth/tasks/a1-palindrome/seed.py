def longest_palindromic_substring(s: str) -> str:
    if not isinstance(s, str):
        raise TypeError("s must be a str")

    n = len(s)
    if n == 0:
        return ""

    best_start = 0
    best_len = 1

    def scan(left, right):
        nonlocal best_start, best_len

        while left >= 0 and right < n and s[left] == s[right]:
            left -= 1
            right += 1

        start = left + 1
        length = right - left - 1

        if length > best_len or (length == best_len and start < best_start):
            best_start = start
            best_len = length

    for center in range(n):
        scan(center, center)
        scan(center, center + 1)

    return s[best_start:best_start + best_len]
