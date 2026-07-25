# Task: Parse a URL query string

Implement a function named `parse_query` that parses a URL query component using `application/x-www-form-urlencoded`-style rules.

## Signature

```python
def parse_query(query: str) -> dict[str, list[str]]:
    ...
```

## Behavioral requirements

- `query` must be a `str`. If it is not a `str`, raise `TypeError`.
- If `query` starts with a single leading question mark (`?`), ignore that one leading question mark before parsing.
  - For example, `"?a=1"` is parsed the same as `"a=1"`.
  - Only one leading question mark is special.
- If the resulting string is empty, return an empty dictionary.
- Split the query string into segments on ampersands (`&`).
- Ignore empty segments, including those caused by leading, trailing, or consecutive ampersands.
- For each non-empty segment:
  - Split on the first equals sign (`=`) only.
  - The part before the first `=` is the key.
  - The part after the first `=` is the value.
  - If there is no `=`, the segment is a key with an empty-string value.
- Decode keys and values after splitting:
  - A plus sign (`+`) decodes to a space (` `).
  - Percent escapes of the form `%HH`, where `HH` are two hexadecimal digits, decode to the corresponding byte.
  - Percent-decoded bytes must be decoded as UTF-8.
  - Hexadecimal digits in percent escapes are case-insensitive.
- If any percent escape is malformed, raise `ValueError`.
  - Examples of malformed escapes include a bare `%`, a `%` followed by only one character, or a `%` followed by non-hexadecimal characters.
- If percent-decoded bytes are not valid UTF-8, let `UnicodeDecodeError` be raised.
- Empty decoded keys are allowed.
- Empty decoded values are allowed.
- Repeated keys must be accumulated in a list of values in their original order.
- The returned dictionary must preserve key insertion order according to each key's first occurrence in the query string.
