# Task: Decode a Run-Length Encoded String

## Overview

Implement two functions: `rle_encode` and `rle_decode` for run-length encoding and decoding of strings.

Run-length encoding (RLE) compresses consecutive repeated characters into a count followed by the character. For example, `"aaabbc"` encodes to `"3a2b1c"`.

## Function Signatures

```python
def rle_encode(s: str) -> str:
    ...

def rle_decode(s: str) -> str:
    ...
```

## What each function must do

### `rle_encode(s: str) -> str`

- Given a plain string `s`, return its run-length encoded form.
- Each run of one or more consecutive identical characters is encoded as the **integer count** immediately followed by the **character**.
- The count is always written (even if it is 1).
- Characters in the input may be any printable ASCII character, including digits and spaces.
- If `s` is empty, return `""`.

**Examples:**
- `"aaabbc"` → `"3a2b1c"`
- `"a"` → `"1a"`
- `"aabb"` → `"2a2b"`
- `""` → `""`
- `"abc"` → `"1a1b1c"`

### `rle_decode(s: str) -> str`

- Given a run-length encoded string `s` (as produced by `rle_encode`), return the original decoded string.
- The encoded string consists of one or more groups, each group being a positive integer (one or more digits) followed by exactly one character.
- Repeat the character the specified number of times.
- If `s` is empty, return `""`.
- If the encoded string is malformed (does not match the expected pattern of integer+character groups), raise a `ValueError`.

**Examples:**
- `"3a2b1c"` → `"aaabbc"`
- `"1a"` → `"a"`
- `"10z"` → `"zzzzzzzzzz"` (ten z's)
- `""` → `""`
- `"3a2b"` → `"aaabb"`

## Behavioral Requirements

1. **Encode empty string**: `rle_encode("")` returns `""`.
2. **Decode empty string**: `rle_decode("")` returns `""`.
3. **Encode single character**: `rle_encode("a")` returns `"1a"`.
4. **Decode single run of 1**: `rle_decode("1a")` returns `"a"`.
5. **Encode all same characters**: `rle_encode("aaaa")` returns `"4a"`.
6. **Encode all distinct characters**: `rle_encode("abcd")` returns `"1a1b1c1d"`.
7. **Encode mixed runs**: `rle_encode("aaabbc")` returns `"3a2b1c"`.
8. **Decode multi-digit counts**: `rle_decode("10z")` returns `"z" * 10`.
9. **Encode/decode roundtrip**: For any non-empty string of printable ASCII characters, `rle_decode(rle_encode(s))` returns `s`.
10. **Decode raises ValueError on malformed input**: `rle_decode("abc")` raises `ValueError` because `"abc"` does not start with a digit.
11. **Decode raises ValueError when string ends with digits**: `rle_decode("3a2")` raises `ValueError` because the trailing `"2"` has no following character.
12. **Encode string with digit characters**: `rle_encode("111")` returns `"31"` (three ones).
13. **Decode handles string containing digit characters**: `rle_decode("31")` returns `"111"` (three ones).
14. **Encode string with spaces**: `rle_encode("a  b")` returns `"1a2 1b"`.
15. **Decode string with spaces**: `rle_decode("1a2 1b")` returns `"a  b"`.
