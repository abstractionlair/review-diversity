# Task: Parse a simplified URL query string

Implement the following function in `solution.py`:

```python
def parse_query(query: str) -> dict[str, list[str]]:
    ...
```

The function parses a URL query string into a dictionary mapping each decoded key to a list of its decoded values.

## Behavioral requirements

- `query` must be a `str`.
  - If `query` is not a string, raise `TypeError`.
- If `query` starts with a single leading question mark (`?`), ignore that first character before parsing.
  - For example, `"?a=1"` is parsed the same as `"a=1"`.
- An empty query string, or a query string that becomes empty after removing a leading `?`, returns an empty dictionary.
  - `""` returns `{}`.
  - `"?"` returns `{}`.
- Split the query into fields on literal ampersand characters (`&`) before percent-decoding.
- Empty fields are ignored.
  - For example, `"a=1&&b=2&"` is parsed as if it were `"a=1&b=2"`.
- For each non-empty field:
  - Split on the first literal equals sign (`=`) only.
  - If there is no equals sign, the field is a key with an empty string value.
  - The key may be an empty string.
  - The value may be an empty string.
- Percent-decoding and plus-decoding are applied to both keys and values after splitting:
  - `+` decodes to a space character.
  - `%HH` decodes to the byte with hexadecimal value `HH`.
  - Both uppercase and lowercase hexadecimal digits are valid.
  - Percent-decoded bytes must form valid UTF-8.
  - Literal non-escaped Unicode characters in the input remain as themselves.
- Percent-encoded delimiters do not act as separators.
  - For example, `%26` decodes to `&` inside a key or value and does not split the query.
  - `%3D` decodes to `=` inside a key or value and does not create another split point.
- If a percent sign is not followed by exactly two hexadecimal digits, raise `ValueError`.
- If percent-decoded bytes are not valid UTF-8, raise `ValueError`.
- If the same decoded key appears more than once, append each decoded value to that key's list in the order encountered.
- The returned dictionary's values must be lists of strings.
