# Task: Decode a Run-Length Encoded String

## Overview

Implement two functions: `rle_encode` and `rle_decode` for run-length encoding and decoding of strings.

Run-length encoding (RLE) compresses consecutive repeated characters into a count followed by the character. For example, `"aaabbc"` becomes `"3a2b1c"`.

## Function Signatures

```python
def rle_encode(s: str) -> str:
    ...

def rle_decode(s: str) -> str:
    ...
```

## What the functions must do

### `rle_encode(s: str) -> str`

- Takes a plain string `s` and returns its run-length encoded representation.
- Each run of consecutive identical characters is represented as the **count** (as a decimal integer) followed immediately by the **character** (no separator between count and character, no separator between runs).
- Example: `"aaabbc"` → `"3a2b1c"`
- Example: `"a"` → `"1a"`
- Example: `"aabbcc"` → `"2a2b2c"`

### `rle_decode(s: str) -> str`

- Takes a run-length encoded string `s` and returns the decoded plain string.
- The encoded string consists of alternating groups of: one or more decimal digits followed by exactly one character.
- Example: `"3a2b1c"` → `"aaabbc"`
- Example: `"10a3b"` → `"aaaaaaaaaabbb"` (counts can be multi-digit)
- Example: `"1a"` → `"a"`

## Behavioral Requirements

1. **Empty string**: Both `rle_encode("")` and `rle_decode("")` must return `""`.
2. **Single character**: `rle_encode("a")` returns `"1a"`; `rle_decode("1a")` returns `"a"`.
3. **Single long run**: `rle_encode("aaaa")` returns `"4a"`; `rle_decode("4a")` returns `"aaaa"`.
4. **All distinct characters**: `rle_encode("abcd")` returns `"1a1b1c1d"`.
5. **Multi-digit counts in decode**: `rle_decode("10x2y")` returns `"xxxxxxxxxx"` + `"yy"` = `"xxxxxxxxxxyyy"` — wait, `"10x2y"` → `"xxxxxxxxxx"` (10 x's) + `"yy"` (2 y's) = `"xxxxxxxxxxyyy"` — actually `"xxxxxxxxxxyyy"` has 10 x's and 2 y's, so `"xxxxxxxxxxyyy"`. Decode must correctly handle counts with more than one digit.
6. **Multi-digit counts in encode**: `rle_encode` with 10 or more consecutive identical characters must produce the correct multi-digit count (e.g., `rle_encode("a" * 12)` → `"12a"`).
7. **Mixed runs**: `rle_encode("aabbbcccc")` → `"2a3b4c"`; `rle_decode("2a3b4c")` → `"aabbbcccc"`.
8. **Digits as characters**: `rle_encode("111")` → `"31"`; `rle_decode("31")` → `"111"`. The character in an encoded token can itself be a digit.
9. **Spaces as characters**: `rle_encode("   ")` → `"3 "`; `rle_decode("3 ")` → `"   "`.
10. **Round-trip**: For any plain string `s`, `rle_decode(rle_encode(s))` must equal `s`.
11. **Decode with count 0**: `rle_decode("0a")` must return `""` (a count of zero means zero repetitions of that character).
12. **Encode result is always non-empty for non-empty input**: If `s` is non-empty, `rle_encode(s)` is non-empty.

## Error Behavior

- Both functions accept any string input and do not raise exceptions for valid inputs as defined above.
- `rle_decode` behavior is only specified for well-formed encoded strings (alternating digit-groups and single characters). Behavior on malformed input is unspecified.

