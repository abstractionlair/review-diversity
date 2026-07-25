# Task: Parse a Single CSV Line

Implement the function:

```python
def parse_csv_line(line: str) -> list[str]:
    ...
```

The function parses one CSV record and returns its fields as a list of strings.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a string, raise `TypeError`.
- The input represents exactly one CSV record and must not contain carriage return (`"\r"`) or newline (`"\n"`) characters.
  - If either character appears anywhere in `line`, raise `ValueError`.
- Commas separate fields, except when the comma appears inside a quoted field.
- An empty input string represents one empty field:
  - `parse_csv_line("")` returns `[""]`.
- Consecutive commas represent empty fields.
  - Example: `"a,,b"` parses as `["a", "", "b"]`.
- A trailing comma creates a final empty field.
  - Example: `"a,b,"` parses as `["a", "b", ""]`.
- A field is quoted only if its first character is a double quote (`"`).
- In a quoted field:
  - The opening quote is not part of the returned value.
  - The quoted field ends at the next unescaped double quote.
  - A pair of double quotes (`""`) inside the quoted field represents one literal double quote in the returned value.
  - Commas inside the quoted field are part of the returned value.
  - After the closing quote, the next character must be either a comma or the end of the input.
    - If any other character appears after the closing quote before a comma or end of input, raise `ValueError`.
  - If the quoted field is not closed before the end of input, raise `ValueError`.
- In an unquoted field:
  - Characters are taken literally until a comma or the end of input.
  - A double quote is not allowed anywhere in an unquoted field.
    - If a double quote appears in an unquoted field, raise `ValueError`.
  - Leading and trailing spaces are preserved; they are not stripped.
- The function must return a `list[str]`.
