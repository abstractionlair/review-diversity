# Task: Parse a single CSV record

Implement a function that parses one CSV record (one line) into its fields.

## Signature

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

## Return type

Return a `list[str]` containing the parsed fields in order.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a `str`, raise `TypeError`.
- The function parses exactly one record. It does not need to handle embedded newlines specially.
- Fields are separated by commas.
- Unquoted fields:
  - Contain all characters literally except comma and double quote.
  - May be empty.
  - Preserve spaces and all other characters exactly as written.
  - A double quote character inside an unquoted field is invalid and must raise `ValueError`.
- Quoted fields:
  - A quoted field starts with a double quote (`"`) as the first character of the field.
  - It ends at the next unescaped double quote.
  - Commas inside quoted fields are part of the field value, not separators.
  - Two consecutive double quotes (`""`) inside a quoted field represent one literal double quote in the returned value.
  - After the closing quote of a quoted field, the next character must be either a comma or the end of the line.
    - Any other character after a closing quote, including a space, is invalid and must raise `ValueError`.
  - If the line ends before a quoted field is closed, raise `ValueError`.
- Empty fields:
  - An empty input string represents one empty field and must return `[""]`.
  - Consecutive commas represent empty fields between them.
  - A trailing comma represents an empty final field.
  - A quoted empty field (`""`) represents an empty string field.
- The function must not strip whitespace from any field.
