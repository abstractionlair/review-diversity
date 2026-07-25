# Task: Decode a Run-Length Encoded String

## Overview

Implement two functions: `rle_encode` and `rle_decode` for run-length encoding and decoding of strings.

Run-length encoding (RLE) compresses a string by replacing consecutive repeated characters with a count followed by the character. Decoding reverses this process.

## Function Signatures

```python
def rle_encode(s: str) -> str:
    ...

def rle_decode(s: str) -> str:
    ...
```

## Encoding Format

- Each "run" in the encoded string is represented as `<count><char>`, where `<count>` is a positive integer and `<char>` is the character.
- A run of length 1 is encoded as `1<char>` (the count 1 is always written explicitly).
- Examples:
  - `"aaabbc"` → `"3a2b1c"`
  - `"a"` → `"1a"`
  - `"aabbcc"` → `"2a2b2c"`
  - `"abcd"` → `"1a1b1c1d"`

## Decoding Format

- The encoded string consists of alternating integer counts and characters: `<count><char><count><char>...`
- Each `<count>` is one or more decimal digits representing a positive integer.
- The decoded string is formed by repeating each `<char>` exactly `<count>` times and concatenating the results.
- Examples:
  - `"3a2b1c"` → `"aaabbc"`
  - `"1a"` → `"a"`
  - `"10a3b"` → `"aaaaaaaaaabbb"` (counts can be multi-digit)

## Behavioral Requirements

1. **Empty string encoding**: `rle_encode("")` returns `""`.
2. **Empty string decoding**: `rle_decode("")` returns `""`.
3. **Single character**: `rle_encode("a")` returns `"1a"`.
4. **All same characters**: `rle_encode("aaaa")` returns `"4a"`.
5. **No consecutive repeats**: `rle_encode("abcd")` returns `"1a1b1c1d"`.
6. **Mixed runs**: `rle_encode("aaabbc")` returns `"3a2b1c"`.
7. **Run of length 1 always writes count**: Every run, including singletons, writes the count explicitly.
8. **Multi-digit counts in decode**: `rle_decode("10a3b")` returns `"aaaaaaaaaabbb"` (ten `a`s followed by three `b`s).
9. **Decode round-trips encode**: For any string `s` containing only printable non-digit characters, `rle_decode(rle_encode(s)) == s`.
10. **Encode round-trips decode**: For any valid encoded string `t`, `rle_encode(rle_decode(t)) == t`.
11. **Invalid decode input — missing character**: If the encoded string ends with digits (i.e., a count with no following character), `rle_decode` raises `ValueError`.
12. **Invalid decode input — starts with non-digit**: If the encoded string starts with a non-digit character, `rle_decode` raises `ValueError`.
13. **Spaces and special characters**: Characters such as spaces and punctuation are encoded/decoded correctly (e.g., `rle_encode("  !")` returns `"2 1!"`).
14. **Count digit characters**: The character being encoded/decoded may itself be a digit (e.g., `rle_encode("111")` returns `"31"`, and `rle_decode("31")` returns `"111"`).

## Error Behavior

- `rle_decode` raises `ValueError` with a descriptive message for any malformed encoded string.
- `rle_encode` raises no errors for any string input (including empty strings and strings containing digits).
