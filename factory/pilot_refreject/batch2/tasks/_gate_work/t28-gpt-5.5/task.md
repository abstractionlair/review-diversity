# Task: Parse a URL-style query string

Implement the following function in Python:

```python
def parse_query_string(query: str) -> dict[str, list[str]]:
    ...
```

The function parses a URL-style query string into a dictionary mapping each decoded key to a list of decoded values.

## Behavioral requirements

- `query` must be a `str`.
  - If `query` is not a `str`, raise `TypeError`.
- If `query` begins with a single leading question mark (`?`), ignore that one character before parsing.
  - Only one leading `?` is ignored.
- Fields are separated by either ampersand (`&`) or semicolon (`;`).
- Empty fields are ignored.
  - This includes empty input, strings containing only separators, repeated separators, and trailing separators.
- Each non-empty field is split into key and value at the first equals sign (`=`).
  - If there is no equals sign, the field is a key with an empty string value.
  - Additional equals signs after the first are part of the value.
- Empty keys are allowed.
- Empty values are allowed.
- Repeated keys are allowed.
  - The returned dictionary must map each key to a list of all values for that key.
  - Values for a repeated key must remain in their original order.
- Keys and values must be decoded using these rules:
  - Plus signs (`+`) decode to a single space character (` `).
  - Percent escapes of the form `%HH`, where each `H` is a hexadecimal digit, decode to the corresponding byte.
  - Consecutive percent-escaped bytes must be decoded together as UTF-8.
  - Unescaped characters remain unchanged.
- Invalid percent escapes must raise `ValueError`.
  - A percent sign not followed by exactly two hexadecimal digits is invalid.
- Percent-escaped bytes that are not valid UTF-8 must raise `ValueError`.
- The returned object must be a `dict[str, list[str]]`.
