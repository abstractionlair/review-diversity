# Task: Longest Palindromic Substring

Implement one function in `solution.py`:

```python
def longest_palindromic_substring(s: str) -> str:
    ...
```

## Behavior

Return the longest contiguous substring of `s` that is a palindrome.

A palindrome reads the same forwards and backwards. The comparison is exact Python string character comparison:

- case-sensitive (`"A"` and `"a"` are different)
- no Unicode normalization
- punctuation, spaces, emoji, and all other characters are treated as ordinary characters

## Tie-breaking

If more than one palindromic substring has the maximum length, return the one with the smallest starting index, i.e. the leftmost maximum-length palindrome.

Examples:

```python
longest_palindromic_substring("babad") == "bab"  # "aba" ties but starts later
longest_palindromic_substring("abcdefg") == "a"  # all length-1 palindromes tie
```

## Edge cases

Your implementation must handle:

- empty string: `"" -> ""`
- a single character: returns that character
- strings where every character is identical, such as `"aaaaaaaa"`, where the whole string is the answer
- strings with no palindrome longer than length 1, returning the leftmost character
- even-length palindromes, such as `"abba"`
- odd-length palindromes, such as `"racecar"`
- multiple maximum-length palindromes, using the leftmost tie-break rule
- arbitrary Unicode characters as normal Python string characters

## Invalid input

If `s` is not an instance of `str`, raise `TypeError`.

## Required complexity

The function must run in **O(n log n) time or better**, where `n = len(s)`. An O(n) solution such as Manacher's algorithm is acceptable.

A straightforward expand-around-center implementation is correct on small inputs but is O(n²) in the worst case and does not satisfy the performance requirement.

## Performance requirement tested

The test suite includes a wall-clock performance test using:

```python
s = "a" * 15000
```

It asserts both:

```python
longest_palindromic_substring(s) == s
```

and that the call completes in under approximately **1.5 seconds**.

This input is a worst case for O(n²) center-expansion approaches, while an O(n) or O(n log n) implementation should finish comfortably within the limit.
