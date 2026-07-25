# Task: Parse a compact duration string

Implement the following function in Python:

```python
def parse_duration(text: str) -> int:
    ...
```

The function parses a compact human-readable duration and returns the total number of seconds as an `int`.

A duration consists of one or more components. Each component is:

```text
<nonnegative decimal integer><unit>
```

The supported units are case-sensitive:

- `d` = days = 86,400 seconds
- `h` = hours = 3,600 seconds
- `m` = minutes = 60 seconds
- `s` = seconds = 1 second

Examples:

```python
parse_duration("45s") == 45
parse_duration("1h30m") == 5400
parse_duration("1d2h3m4s") == 93784
```

## Behavioral requirements

- `text` must be a `str`.
  - If `text` is not a `str`, raise `TypeError`.
- Leading and trailing whitespace is allowed and ignored.
- Whitespace is allowed:
  - between components, such as `"1h 30m"`;
  - between a number and its unit, such as `"2 h"`;
  - in both places at once, such as `" 2 h   5 m "`.
- Components may also appear with no whitespace between them, such as `"1h30m"`.
- The duration must contain at least one valid component.
  - An empty string or a string containing only whitespace is invalid and must raise `ValueError`.
- Component numbers must contain decimal digits only.
  - Zero is allowed, such as `"0s"`.
  - Signed numbers are invalid, such as `"-1h"` or `"+1h"`.
  - Decimal numbers are invalid, such as `"1.5h"`.
- Units are case-sensitive.
  - Uppercase units such as `"1H"` are invalid.
- Repeated units are allowed and should be summed.
  - For example, `"1m 2m 30s"` returns `180`.
- The entire input string must be consumed by valid components and whitespace.
  - Missing units, missing numbers, unknown units, or trailing non-whitespace text are invalid.
  - Invalid inputs must raise `ValueError`.
