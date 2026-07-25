# Task: Parse Compact Duration Strings

Implement a function:

```python
def parse_duration(text: str) -> int:
    ...
```

The function parses a compact duration string and returns the total duration in seconds.

## Duration format

A valid duration string contains one or more duration components. Each component is:

```text
<non-negative decimal integer><unit>
```

where `<unit>` is one of:

- `d` for days, equal to 86,400 seconds
- `h` for hours, equal to 3,600 seconds
- `m` for minutes, equal to 60 seconds
- `s` for seconds, equal to 1 second

Examples of valid components include `2d`, `0h`, `15m`, and `007s`.

Components may be written directly next to each other, such as `1h30m`, or separated by ASCII whitespace, such as `1h 30m`.

## Behavioral requirements

- `parse_duration(text)` must return an `int` number of seconds.
- `text` must be a `str`. If `text` is not a string, raise `TypeError`.
- The input may have leading or trailing ASCII whitespace.
- Components may be separated by zero or more ASCII whitespace characters.
- Whitespace is not allowed inside a component:
  - `1h 30m` is valid.
  - `1 h` is invalid.
- At least one component is required.
  - An empty string or a string containing only whitespace is invalid.
- Component numbers must be non-negative decimal integers using digits `0` through `9`.
  - Leading zeroes are allowed.
  - Signs are not allowed: `+1h` and `-1h` are invalid.
  - Decimal values are not allowed: `1.5h` is invalid.
- Unit letters are lowercase only.
  - `1h` is valid.
  - `1H` is invalid.
- Units may appear at most once.
  - `1h30m` is valid.
  - `1h2h` is invalid.
- If more than one unit appears, units must appear in descending order of size: `d`, then `h`, then `m`, then `s`.
  - `2d3h4m5s` is valid.
  - `30m1h` is invalid.
- A total duration of zero is valid.
  - `0s` must return `0`.
  - `0d0h0m0s` must return `0`.
- If the string does not exactly match the valid format described above, raise `ValueError`.
