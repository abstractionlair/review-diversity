# Task: Run-Length Encoding and Decoding

Implement two functions, `rle_encode` and `rle_decode`, that perform run-length encoding and decoding on strings.

## Function Signatures

```python
def rle_encode(s: str) -> str:
    ...

def rle_decode(s: str) -> str:
    ...
```

## Description

### `rle_encode(s: str) -> str`

Given a string `s`, return its run-length encoded representation.

Run-length encoding replaces consecutive runs of the same character with the count followed by the character. **If a character appears only once in a run (a run of length 1), the count `1` is omitted** — only the character itself is written.

Examples:
- `"aabbbcccc"` → `"2a3b4c"`
- `"abcd"` → `"abcd"` (each character appears once, no counts)
- `"aaab"` → `"3ab"`
- `"aabb"` → `"2a2b"`
- `""` → `""`

### `rle_decode(s: str) -> str`

Given a run-length encoded string `s`, return the decoded original string.

The encoded string consists of alternating optional integer counts and characters. A count is a sequence of one or more decimal digits immediately preceding a character. If no digits precede a character, the count is assumed to be `1`.

Examples:
- `"2a3b4c"` → `"aabbbcccc"`
- `"abcd"` → `"abcd"`
- `"3ab"` → `"aaab"`
- `"2a2b"` → `"aabb"`
- `""` → `""`
- `"10a"` → `"aaaaaaaaaa"` (count can be more than one digit)

## Behavioral Requirements

1. **Empty string**: Both `rle_encode("")` and `rle_decode("")` must return `""`.
2. **Single character string**: `rle_encode("a")` returns `"a"` (no count prefix); `rle_decode("a")` returns `"a"`.
3. **Run of length 1**: In the encoded output, a run of exactly one character is written without a count prefix (just the character).
4. **Run of length > 1**: In the encoded output, a run of N > 1 consecutive identical characters is written as the decimal integer N followed by the character.
5. **Multi-digit counts**: `rle_decode` must correctly handle counts with more than one digit (e.g., `"10a"` → ten `'a'` characters).
6. **All same characters**: `rle_encode("aaaa")` → `"4a"`; `rle_decode("4a")` → `"aaaa"`.
7. **No consecutive duplicates**: `rle_encode("abcd")` → `"abcd"` (each run has length 1).
8. **Mixed runs**: Strings with a mixture of runs of length 1 and runs of length > 1 are handled correctly.
9. **Round-trip**: For any string composed of letters, `rle_decode(rle_encode(s)) == s`.
10. **Invalid input**: If either function receives a non-string argument, raise a `TypeError`.
11. **Digits in input to `rle_encode`**: If the input string to `rle_encode` contains digit characters, they are treated as ordinary characters and encoded like any other character (e.g., `"111"` → `"31"`).
12. **Encoded string with digit characters as data**: After encoding a string containing digits, the resulting encoded string may be ambiguous for `rle_decode` — this ambiguity is acceptable. The round-trip guarantee (requirement 9) applies only to strings composed entirely of non-digit characters (letters, punctuation, spaces, etc.).

## Error Behavior

- `rle_encode(s)`: raises `TypeError` if `s` is not a `str`.
- `rle_decode(s)`: raises `TypeError` if `s` is not a `str`.
