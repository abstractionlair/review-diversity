def longest_palindromic_substring(s: str) -> str:
    if not isinstance(s, str):
        raise TypeError("s must be a str")

    n = len(s)
    if n == 0:
        return ""

    odd = [0] * n
    left = 0
    right = -1

    for i in range(n):
        if i > right:
            radius = 1
        else:
            mirror = left + right - i
            radius = min(odd[mirror], right - i + 1)

        while i - radius >= 0 and i + radius < n and s[i - radius] == s[i + radius]:
            radius += 1

        odd[i] = radius

        new_left = i - radius + 1
        new_right = i + radius - 1
        if new_right > right:
            left = new_left
            right = new_right

    even = [0] * n
    left = 0
    right = -1

    for i in range(n):
        if i > right:
            radius = 0
        else:
            mirror = left + right - i + 1
            radius = min(even[mirror], right - i + 1)

        while i - radius - 1 >= 0 and i + radius < n and s[i - radius - 1] == s[i + radius]:
            radius += 1

        even[i] = radius

        new_left = i - radius
        new_right = i + radius - 1
        if new_right > right:
            left = new_left
            right = new_right

    best_start = 0
    best_len = 1

    for i, radius in enumerate(odd):
        length = 2 * radius - 1
        start = i - radius + 1
        if length > best_len or (length == best_len and start < best_start):
            best_start = start
            best_len = length

    for i, radius in enumerate(even):
        length = 2 * radius
        start = i - radius
        if length > best_len or (length == best_len and start < best_start):
            best_start = start
            best_len = length

    return s[best_start:best_start + best_len]
