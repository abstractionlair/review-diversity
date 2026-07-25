# Task: Run-Length Encoding and Decoding

## Overview

Implement two functions, `rle_encode` and `rle_decode`, that perform run-length encoding and decoding of strings.

## Function Signatures

```python
def rle_encode(s: str) -> str:
    ...

def rle_decode(s: str) -> str:
    ...
```

## Description

### `rle_encode(s: str) -> str`

Encodes a string using run-length encoding. Consecutive repeated characters are replaced by the count followed by the character. If a character appears only once in a run, the count **must be omitted** (do not write `1A`, write `A`).

**Examples:**
- `"AAABBC"` → `"3A2BC"`
- `"AABAA"` → `"2AB2A"`
- `"ABC"` → `"ABC"`
- `""` → `""`
- `"AAAA"` → `"4A"`

### `rle_decode(s: str) -> str`

Decodes a run-length encoded string back to the original string. A digit (or sequence of digits) immediately before a character indicates how many times that character is repeated. If there is no digit before a character, it appears exactly once.

**Examples:**
- `"3A2BC"` → `"AAABBC"`
- `"2AB2A"` → `"AABAA"`
- `"ABC"` → `"ABC"`
- `""` → `""`
- `"4A"` → `"AAAA"`
- `"12A"` → `"AAAAAAAAAAAA"` (twelve A's)

## Behavioral Requirements

1. **Empty string**: Both `rle_encode("")` and `rle_decode("")` must return `""`.
2. **Single character**: `rle_encode("A")` returns `"A"` (no count prefix); `rle_decode("A")` returns `"A"`.
3. **Run of length 1**: A run of exactly one character in the encoded output must have **no** numeric prefix. Decoding a character with no numeric prefix yields exactly one copy.
4. **Run of length > 1**: The count is written as a decimal integer immediately before the character, with no spaces.
5. **Multi-digit counts**: Counts ≥ 10 are represented as their full decimal string (e.g., `"12A"` decodes to 12 A's). `rle_encode` must correctly produce multi-digit counts for runs of 10 or more characters.
6. **Mixed runs**: A string with alternating single and multi-character runs is handled correctly (e.g., `"AABBA"` → `"2A2BA"`).
7. **All same character**: A string of all identical characters encodes to `"<count><char>"`.
8. **Digits in input to encode**: If the input string to `rle_encode` contains digit characters, they are treated as ordinary characters and encoded the same way (e.g., `"111"` → `"31"`, `"2233"` → `"223"` wait — `"2233"` → `"222"` — no: `"2233"` encodes as `"222"` is wrong. Concretely: `"2233"` → `"2223"` because there are two `'2'`s followed by two `'3'`s → `"222"` no. Let's be precise: `"2233"` → the run of two `'2'` characters encodes as `"22"`, the run of two `'3'` characters encodes as `"23"`, so the full encoding is `"2223"`.
8. **Digits in input**: If the input to `rle_encode` contains digit characters, they are treated as ordinary characters. For example, `"111"` (three `'1'` characters) encodes as `"31"` and `"2233"` (two `'2'`s then two `'3'`s) encodes as `"2223"`.
9. **Case sensitivity**: Uppercase and lowercase letters are treated as distinct characters. `"aA"` encodes as `"aA"` (two runs of length 1).
10. **Roundtrip**: For any string `s` composed of non-digit characters, `rle_decode(rle_encode(s)) == s`.
11. **Invalid decode input**: `rle_decode` does not need to handle inputs that are malformed in ways not producible by `rle_encode` (e.g., a trailing digit with no following character). Behavior in such cases is undefined.

## Error Behavior

- Both functions accept any string and return a string.
- No exceptions are raised for valid inputs.
