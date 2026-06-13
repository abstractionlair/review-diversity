# Task: Decode a Run-Length Encoded String

## Overview

Implement two functions:
1. `rle_encode(s: str) -> str` — encodes a string using run-length encoding.
2. `rle_decode(s: str) -> str` — decodes a run-length encoded string back to the original.

## Function Signatures

```python
def rle_encode(s: str) -> str: ...
def rle_decode(s: str) -> str: ...
```

## Encoding Format

Run-length encoding (RLE) compresses consecutive repeated characters. The encoded format is:

- Each group of one or more identical consecutive characters is represented as `<count><character>`.
- The count is always written, even if it is `1`.
- Characters are single ASCII printable characters (no digits in the input to `rle_encode`).

**Examples:**
- `"aaa"` → `"3a"`
- `"ab"` → `"1a1b"`
- `"aaabbc"` → `"3a2b1c"`
- `""` → `""`

## Decoding Format

`rle_decode` takes a string produced by `rle_encode` (or any valid RLE string) and returns the original string.

- Each token is a positive integer (one or more digits) followed by a single character.
- The integer may be more than one digit (e.g., `"12a"` means twelve `'a'` characters).
- Tokens appear consecutively with no separators.

**Examples:**
- `"3a2b1c"` → `"aaabbc"`
- `"1a1b"` → `"ab"`
- `"12a"` → `"aaaaaaaaaaaa"` (12 a's)
- `""` → `""`

## Behavioral Requirements

1. **Empty string**: Both `rle_encode("")` and `rle_decode("")` must return `""`.
2. **Single character**: `rle_encode("a")` returns `"1a"`; `rle_decode("1a")` returns `"a"`.
3. **All same characters**: `rle_encode("aaaa")` returns `"4a"`; `rle_decode("4a")` returns `"aaaa"`.
4. **All different characters**: `rle_encode("abcd")` returns `"1a1b1c1d"`; decoding that returns `"abcd"`.
5. **Run counts of 1 are always included** in the encoded output (never omitted).
6. **Multi-digit counts**: `rle_decode("12a3b")` returns `"aaaaaaaaaaaa" + "bbb"` (12 a's then 3 b's). Encoding a string with 12+ consecutive identical characters must produce a multi-digit count.
7. **Mixed runs**: `rle_encode("aaabbc")` returns `"3a2b1c"`.
8. **Round-trip**: For any string `s` containing no digit characters, `rle_decode(rle_encode(s)) == s`.
9. **Decode with multi-digit count at start**: `rle_decode("10x")` returns `"xxxxxxxxxx"` (10 x's).
10. **Case sensitivity**: `rle_encode("aAbB")` returns `"1a1A1b1B"` — uppercase and lowercase are distinct characters.
11. **Invalid input to `rle_decode`**: If the encoded string is malformed (e.g., a count of `0`, or a token with no character after the digits, or the string starts with a non-digit), raise a `ValueError`.
12. **Zero count is invalid**: `rle_decode("0a")` must raise `ValueError`.
13. **Spaces are valid characters**: `rle_encode("a  b")` returns `"1a2 1b"`; decoding that returns `"a  b"`.
