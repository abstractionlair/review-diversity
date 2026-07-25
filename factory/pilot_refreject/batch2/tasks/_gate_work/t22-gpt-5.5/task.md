# Task: Parse one CSV record

Implement a function that parses a single CSV record into its fields.

## Signature

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a `str`, raise `TypeError`.
- Return a `list[str]` containing the fields in the record.
- Commas separate fields unless the comma appears inside a quoted field.
  - Example: `"a,b",c` parses as `["a,b", "c"]`.
- The empty string represents one empty field.
  - `""` parses as `[""]`.
- Empty fields are allowed at the beginning, middle, and end of a record.
  - `,a,,` parses as `["", "a", "", ""]`.
- A field is quoted only when its first character is a double quote (`"`).
  - The opening quote is not included in the returned field value.
  - The closing quote is not included in the returned field value.
- Inside a quoted field, two consecutive double quotes (`""`) represent one literal double quote character.
  - Example: `"a ""quoted"" word"` parses as `['a "quoted" word']`.
- Quoted fields may be empty.
  - `""` parses as `[""]`.
- Whitespace is ordinary data and must be preserved exactly.
  - Do not trim spaces or tabs.
- Unquoted fields may contain any character except comma and double quote.
- A double quote appearing inside an unquoted field is invalid and must raise `ValueError`.
  - This includes a quote after leading whitespace, because then the quote is not the first character of the field.
- After a quoted field is closed, the next character must be either a comma or the end of the input.
  - Any other character after the closing quote must raise `ValueError`.
- An unterminated quoted field must raise `ValueError`.
