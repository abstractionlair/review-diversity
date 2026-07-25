# Task: Parse a compact duration string

Implement the following function in `solution.py`:

```python
def parse_duration(text: str) -> int:
    ...
```

The function parses a human-readable duration string and returns the total duration in seconds.

## Duration format

A valid duration string contains one or more components. Each component has:

1. A non-negative integer written with ASCII digits `0` through `9`
2. Optional whitespace
3. A unit character

Supported units are:

| Unit | Meaning | Seconds |
|---|---:|---:|
| `d` | days | 86400 |
| `h` | hours | 3600 |
| `m` | minutes | 60 |
| `s` | seconds | 1 |

Examples of valid strings:

```python
"1h"
"2d 3h 4m 5s"
"1h30m"
"001 h   02 m"
"0s"
```

## Behavioral requirements

- `parse_duration(text: str) -> int` must return the total number of seconds represented by `text`.
- `text` must be a `str`. If it is not a string, raise `TypeError`.
- The input must contain at least one component. Empty strings and strings containing only whitespace are invalid and must raise `ValueError`.
- Components may be adjacent or separated by any amount of whitespace.
- Whitespace is allowed:
  - before the first component,
  - between components,
  - between a component's integer and its unit,
  - after the last component.
- Whitespace is not allowed inside the integer digits themselves.
- Component integers must contain at least one ASCII digit.
- Component integers may have leading zeroes.
- Component integers must be non-negative. A leading `+` or `-` sign is invalid.
- Decimal numbers such as `"1.5h"` are invalid.
- A number without a following unit is invalid.
- A unit without a preceding number is invalid.
- Units are case-sensitive. Only lowercase `d`, `h`, `m`, and `s` are valid.
- Units must appear in descending duration order: `d`, then `h`, then `m`, then `s`.
  - For example, `"1d 2h 3m 4s"` is valid.
  - `"1m 1h"` is invalid because hours appear after minutes.
- Each unit may appear at most once.
  - For example, `"1h 2h"` is invalid.
- Unknown characters or unsupported units must raise `ValueError`.
- For all invalid duration strings, raise `ValueError`.
