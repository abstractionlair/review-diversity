# Task: Split a single delimited record with CSV-style quoting

Implement the following function in `solution.py`:

```python
def split_record(line: str, delimiter: str = ",") -> list[str]:
    ...
```

The function parses one record string into fields, using a one-character delimiter and CSV-style double-quote escaping.

## Behavioral requirements

- `line` must be a `str`.
  - If `line` is not a `str`, raise `TypeError`.
- `delimiter` must be a `str`.
  - If `delimiter` is not a `str`, raise `TypeError`.
- `delimiter` must be exactly one character long.
  - If it is empty or longer than one character, raise `ValueError`.
- `delimiter` must not be a double quote (`"`), newline (`"\n"`), or carriage return (`"\r"`).
  - If it is any of those characters, raise `ValueError`.
- `line` represents exactly one record and must not contain newline (`"\n"`) or carriage return (`"\r"`) characters.
  - If either appears anywhere in `line`, raise `ValueError`.

Parsing rules:

- Fields are separated by the delimiter.
- An empty input string represents one empty field and must return `[""]`.
- Consecutive delimiters represent empty fields between them.
- A delimiter at the end of the line represents a final empty field.
- Whitespace is ordinary data and must not be stripped or ignored.
- A field is quoted only if its first character is a double quote (`"`).
- In a quoted field:
  - The opening quote is not part of the returned field value.
  - The field continues until a closing unescaped double quote.
  - A doubled quote sequence (`""`) represents one literal double quote in the returned field value.
  - Delimiters inside the quoted field are literal data, not separators.
  - Quoted fields may be empty.
- After a quoted field closes, the next character must be either the delimiter or the end of the line.
  - Any other character, including whitespace, after the closing quote is invalid and must raise `ValueError`.
- In an unquoted field:
  - Characters are read until the delimiter or end of line.
  - A double quote character is not allowed anywhere in an unquoted field and must raise `ValueError`.
- If a quoted field is opened but no closing quote is found, raise `ValueError`.

The function must return a `list[str]` containing the parsed field values.
