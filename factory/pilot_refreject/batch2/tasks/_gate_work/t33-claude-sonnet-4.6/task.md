# Task: Decode a Run-Length Encoded String

## Overview

Implement two functions, `rle_encode` and `rle_decode`, that perform run-length encoding and decoding on strings.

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

Encodes a plain string into its run-length encoded form.

- Each group of consecutive identical characters is replaced by the count of that character followed by the character itself.
- The count is always written, even if it is 1.
- Returns an empty string if `s` is empty.

**Examples:**
- `rle_encode("aaabbc")` → `"3a2b1c"`
- `rle_encode("a")` → `"1a"`
- `rle_encode("aabb")` → `"2a2b"`
- `rle_encode("")` → `""`
- `rle_encode("abcd")` → `"1a1b1c1d"`

### `rle_decode(s: str) -> str`

Decodes a run-length encoded string back to the original plain string.

- The encoded string consists of alternating integer counts and characters.
- Each count is one or more decimal digits, immediately followed by exactly one character.
- Returns an empty string if `s` is empty.
- If `s` is not a valid encoded string, raises `ValueError` with a message containing the word `"invalid"` (case-insensitive).

**Examples:**
- `rle_decode("3a2b1c")` → `"aaabbc"`
- `rle_decode("1a")` → `"a"`
- `rle_decode("10a")` → `"aaaaaaaaaa"` (ten a's)
- `rle_decode("")` → `""`
- `rle_decode("2a2b")` → `"aabb"`

## Behavioral requirements

1. `rle_encode("")` returns `""`.
2. `rle_decode("")` returns `""`.
3. `rle_encode` always writes the count even when it is 1 (single-character runs).
4. `rle_encode` and `rle_decode` are inverses: `rle_decode(rle_encode(s)) == s` for any valid string.
5. `rle_decode` handles counts with multiple digits (e.g., `"10a"` → ten a's).
6. `rle_decode` raises `ValueError` (message contains `"invalid"`, case-insensitive) when the encoded string is malformed — for example:
   - A string that starts with a non-digit character (e.g., `"a3b"`).
   - A string that ends with digits but no trailing character (e.g., `"3a2"`).
   - A string containing only digits with no characters (e.g., `"123"`).
7. `rle_encode` handles a string of all identical characters (e.g., `"aaaa"` → `"4a"`).
8. `rle_encode` handles strings where every character is different (e.g., `"abcd"` → `"1a1b1c1d"`).
9. `rle_decode` correctly reconstructs strings with multi-character runs (e.g., `"3a2b1c"` → `"aaabbc"`).
10. `rle_decode` with a count of zero (e.g., `"0a"`) is valid and produces an empty contribution from that token (results in an empty string for `"0a"`).
