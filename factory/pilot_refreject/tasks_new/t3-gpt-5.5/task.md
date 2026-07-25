# Task: Parse a URL-style query string

Implement a function:

```python
def parse_query(query: str) -> dict[str, list[str]]:
    ...
```

The function parses a URL-style query string into a dictionary mapping each decoded parameter name to a list of decoded values, preserving the order in which values appear for each name.

## Behavioral requirements

- `query` must be a `str`.
  - If `query` is not a `str`, raise `TypeError`.
- If `query` starts with a single leading question mark (`?`), ignore that question mark before parsing.
  - Only one leading `?` is ignored.
  - For example, `"??a=1"` is parsed as the query string `"?a=1"`.
- Split parameters on ampersands (`&`).
- Empty parameter segments are ignored.
  - For example, `""`, `"?"`, `"&&"`, and `"a=1&&"` contain no parameter for the empty segments.
- Each non-empty parameter segment is interpreted as follows:
  - If it contains an equals sign (`=`), split on the first `=` only.
    - The text before the first `=` is the parameter name.
    - The text after the first `=` is the parameter value and may itself contain `=`.
  - If it does not contain `=`, the entire segment is the parameter name and its value is the empty string `""`.
- Empty parameter names are allowed.
  - For example, `"=value"` produces a parameter whose name is `""`.
- Duplicate parameter names are allowed.
  - The returned dictionary maps each name to a list of all values for that name in encounter order.
- Percent-decoding rules:
  - A plus sign (`+`) represents a space character (`" "`).
  - Percent escapes of the form `%HH`, where `HH` are two hexadecimal digits, represent one byte.
  - Percent-decoded bytes must be decoded as UTF-8.
  - Percent-decoding applies to both parameter names and parameter values.
  - `%2B` decodes to a literal plus sign (`"+"`), not a space.
- Invalid percent encoding must raise `ValueError`.
  - This includes a `%` not followed by exactly two hexadecimal digits.
- Percent-decoded bytes that are not valid UTF-8 must raise `ValueError`.
- Return a `dict[str, list[str]]`.
  - Dictionary key insertion order should naturally reflect first encounter order, as in normal Python dictionaries.
