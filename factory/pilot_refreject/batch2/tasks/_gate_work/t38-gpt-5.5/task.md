# Task: Parse a single CSV line

Implement a function that parses one comma-separated value (CSV) record.

## Signature

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

## Behavioral requirements

- The function accepts a single argument `line`.
- If `line` is not a `str`, raise `TypeError`.
- Return a `list[str]` containing the parsed fields.
- Commas separate fields.
- Empty fields are valid:
  - An empty input string `""` represents one empty field and must return `[""]`.
  - Consecutive commas produce empty fields between them.
  - A trailing comma produces a final empty field.
- Unquoted fields:
  - Contain all characters up to the next comma or the end of the string.
  - Preserve spaces and all other non-comma, non-quote characters exactly.
  - Must not contain a double quote character (`"`). If a quote appears in an unquoted field, raise `ValueError`.
- Quoted fields:
  - A quoted field must begin with `"` as the first character of the field.
  - The field ends at the next unescaped `"`.
  - Commas inside quoted fields are part of the field value, not separators.
  - Escaped quotes inside quoted fields are represented by two consecutive quotes (`""`) and become one literal quote (`"`) in the output.
  - A quoted field may be empty, e.g. `""` parses as `""`.
- After a quoted field closes, the next character must be either a comma or the end of the string. If any other character appears after the closing quote, raise `ValueError`.
- If the input ends before a quoted field is closed, raise `ValueError`.

## Examples

```python
parse_csv_line("a,b,c") == ["a", "b", "c"]
parse_csv_line("") == [""]
parse_csv_line(",a,,b,") == ["", "a", "", "b", ""]
parse_csv_line('"a,b",c') == ["a,b", "c"]
parse_csv_line('"a""b",c') == ['a"b', "c"]
```
