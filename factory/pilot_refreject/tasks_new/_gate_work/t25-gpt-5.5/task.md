# Task: Parse a URL query string

Implement the following function in Python:

```python
def parse_query_string(query: str) -> dict[str, list[str]]:
    ...
```

The function parses an `application/x-www-form-urlencoded` style query string into a dictionary mapping decoded parameter names to lists of decoded values.

## Behavioral requirements

- `query` must be a `str`.
  - If `query` is not a `str`, raise `TypeError`.
- If `query` begins with exactly one leading question mark (`?`), ignore that one character before parsing.
  - For example, `"?a=1"` is parsed like `"a=1"`.
  - Only one leading `?` is removed; any additional `?` is part of the first field.
- If the query string is empty after removing the optional leading `?`, return `{}`.
- Fields are separated by literal ampersand characters (`&`).
- Empty fields are ignored.
  - Empty fields can occur from consecutive separators, a leading separator, or a trailing separator.
- Each non-empty field is split into name and value at the first literal equals sign (`=`).
  - If a field contains no literal `=`, its value is the empty string.
  - Additional `=` characters after the first one are part of the value.
- Decode each name and value after splitting fields.
- Decoding rules:
  - A plus sign (`+`) decodes to a space character (` `).
  - Percent escapes of the form `%HH`, where `HH` are two hexadecimal digits, decode to the corresponding byte.
  - Percent escapes are case-insensitive.
  - Percent-decoded bytes are interpreted as UTF-8.
  - Literal non-escaped Unicode characters are preserved.
- If a percent escape is incomplete or contains non-hexadecimal characters, raise `ValueError`.
- If percent-decoded bytes are not valid UTF-8, raise `ValueError`.
- Decoded parameter names may be empty strings.
- Decoded parameter values may be empty strings.
- If the same decoded parameter name appears multiple times, preserve all values in their original order in the list for that name.
- Return a plain `dict[str, list[str]]`.
