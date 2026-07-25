# Task: Parse a human-readable duration string

Implement the following function:

```python
def parse_duration(text: str) -> int:
    ...
```

The function parses a duration expression and returns the total number of seconds as an `int`.

## Behavioral requirements

- `text` must be a `str`.
  - If `text` is not a `str`, raise `TypeError`.
- Leading and trailing whitespace are allowed and ignored.
- An empty string, or a string containing only whitespace, is invalid and must raise `ValueError`.
- A valid duration contains one or more components.
- Each component has:
  1. a non-negative base-10 integer quantity made only of digits `0-9`
  2. optional whitespace
  3. a lowercase unit
- Supported units are:

| Unit strings | Seconds multiplier |
| --- | ---: |
| `s`, `sec`, `second`, `seconds` | 1 |
| `m`, `min`, `minute`, `minutes` | 60 |
| `h`, `hour`, `hours` | 3600 |
| `d`, `day`, `days` | 86400 |
| `w`, `week`, `weeks` | 604800 |

- Components may be separated by zero or more whitespace characters.
  - For example, both `"1h30m"` and `"1 h 30 m"` are valid.
- Repeated units are allowed and must be summed.
  - For example, `"1h 30m 30m"` returns `7200`.
- Quantity `0` is allowed.
- Leading zeroes in quantities are allowed.
  - For example, `"007s"` returns `7`.
- Unit names are case-sensitive.
  - Uppercase or mixed-case units are invalid.
- The entire input string must be consumed by valid components.
  - Any unexpected character, missing quantity, missing unit, sign character, decimal point, or unknown unit must raise `ValueError`.
- The return value is the sum of all parsed components in seconds.
