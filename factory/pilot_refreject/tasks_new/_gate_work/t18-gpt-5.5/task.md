# Task: Parse a URL-style query string

Implement the following function in `solution.py`:

```python
def parse_query_string(query: str) -> dict[str, list[str]]:
    ...
```

The function parses a URL-style query string into a dictionary mapping each decoded key to a list of its decoded values.

## Behavioral requirements

- `query` must be a `str`.
  - If `query` is not a `str`, raise `TypeError`.
- A single leading question mark (`?`) is optional and must be ignored.
  - For example, `"?a=1"` is parsed the same as `"a=1"`.
- An empty query string, or a query string that becomes empty after removing one leading `?`, returns `{}`.
  - For example, `""` and `"?"` both return `{}`.
- Parameters are separated only by ampersands (`&`).
  - Empty parameter segments are ignored.
  - For example, `"a=1&&b=2&"` is parsed as `{"a": ["1"], "b": ["2"]}`.
- Each non-empty parameter segment is split into key and value at the first equals sign (`=`).
  - If there is no equals sign, the value is the empty string.
  - Additional equals signs are part of the value.
  - For example, `"token=a=b"` becomes `{"token": ["a=b"]}`.
- Empty keys and empty values are allowed.
  - For example, `"=x&empty="` becomes `{"": ["x"], "empty": [""]}`.
- Repeated keys must be preserved by appending values to a list in encounter order.
  - For example, `"a=1&a=2"` becomes `{"a": ["1", "2"]}`.
- Keys and values are decoded after splitting parameters.
- Decoding rules:
  - A plus sign (`+`) decodes to a space character (` `).
  - Percent escapes of the form `%HH`, where `HH` are two hexadecimal digits, decode to the corresponding byte.
  - Percent-decoded bytes are interpreted as UTF-8.
  - Literal non-percent characters are preserved as their UTF-8 text.
  - Percent-encoded delimiters do not act as separators after decoding. For example, `"a%26b=c%3Dd"` has one key, `"a&b"`, and one value, `"c=d"`.
- Invalid percent encoding raises `ValueError`.
  - This includes a `%` not followed by exactly two hexadecimal digits.
- Percent escapes that produce invalid UTF-8 raise `ValueError`.
