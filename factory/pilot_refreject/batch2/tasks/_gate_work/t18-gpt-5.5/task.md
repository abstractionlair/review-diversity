# Task: Parse a duration string

Implement the following function in `solution.py`:

```python
def parse_duration(text: str) -> int:
    ...
```

The function parses a human-readable duration string and returns the total duration in seconds as an `int`.

A duration string is made of one or more components. Each component consists of:

1. A non-negative decimal integer, followed by
2. Optional ASCII whitespace, followed by
3. A unit character.

Supported unit characters are case-sensitive:

- `"d"` = days = 86,400 seconds
- `"h"` = hours = 3,600 seconds
- `"m"` = minutes = 60 seconds
- `"s"` = seconds = 1 second

Examples:

```python
parse_duration("45s") == 45
parse_duration("1h30m") == 5400
parse_duration("2d 4h 5m") == 187500
```

## Behavioral requirements

- The exact function signature must be `parse_duration(text: str) -> int`.
- The return value must be an `int` total number of seconds.
- Components may be adjacent, separated by ASCII whitespace, or both:
  - `"1h30m"` is valid.
  - `"1h 30m"` is valid.
  - `"1 h 30 m"` is valid.
- ASCII whitespace may appear:
  - before the first component,
  - after the last component,
  - between components,
  - between a component's number and its unit.
- ASCII whitespace means any of: space, tab, newline, carriage return, form feed, or vertical tab.
- Integer values may contain leading zeroes.
- Zero-valued components are valid.
- Duplicate units are valid and must be summed, not rejected.
  - For example, `"1h 30m 2h"` equals 3 hours and 30 minutes.
- The input must contain at least one complete component after trimming whitespace.
- If `text` is not a `str`, raise `TypeError`.
- If `text` is a `str` but is malformed, raise `ValueError`.
- Malformed strings include, but are not limited to:
  - the empty string,
  - strings containing only whitespace,
  - a number without a following unit,
  - a unit without a preceding number,
  - negative numbers or signed numbers,
  - decimal numbers,
  - unsupported units,
  - uppercase unit letters,
  - any extra non-whitespace characters.
