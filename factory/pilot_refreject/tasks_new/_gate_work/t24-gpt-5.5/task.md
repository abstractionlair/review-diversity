# Task: Parse a human-readable duration string

Implement the following function in Python:

```python
def parse_duration(text: str) -> int:
    ...
```

The function parses a duration string made of one or more numeric components and returns the total duration in seconds as an `int`.

Each component consists of:
1. an unsigned integer written with ASCII digits `0` through `9`
2. optional whitespace
3. a lowercase unit character

Supported unit characters are:

| Unit | Meaning |
|---|---:|
| `d` | days, 86400 seconds |
| `h` | hours, 3600 seconds |
| `m` | minutes, 60 seconds |
| `s` | seconds, 1 second |

Examples:

```python
parse_duration("1h30m") == 5400
parse_duration("2d 4h") == 187200
parse_duration("10 m 5 s") == 605
```

## Behavioral requirements

- The function signature must be exactly `parse_duration(text: str) -> int`.
- If `text` is not a `str`, raise `TypeError`.
- Leading and trailing whitespace are allowed.
- Whitespace is allowed:
  - between components, such as `"1h 30m"`
  - between a component's number and unit, such as `"10 m"`
- Whitespace is not allowed inside a number. For example, `"1 0s"` is invalid because it is not the number `10`.
- Components may appear in any order. For example, `"30s2h1d"` is valid.
- Each unit may appear at most once. For example, `"1h2h"` is invalid.
- At least one component must be present. Empty strings and strings containing only whitespace are invalid.
- Component numbers must contain at least one ASCII digit.
- Component numbers are non-negative integers. Zero is allowed, including an overall duration of zero such as `"0s"` or `"0d0h0m0s"`.
- Negative numbers, plus signs, decimal points, separators such as commas, and any other non-whitespace characters are invalid.
- Units are case-sensitive. Only lowercase `d`, `h`, `m`, and `s` are valid.
- If the string is malformed in any way, raise `ValueError`.
- Return the total number of seconds as an `int`.
