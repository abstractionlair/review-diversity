# Task: Parse a compact duration string

Implement the following function in `solution.py`:

```python
def parse_duration(text: str) -> int:
    ...
```

Return type: `int`

## Description

`parse_duration` parses a compact duration string and returns the total duration in seconds.

A duration string is made of one or more components. Each component is:

```text
<unsigned decimal integer><unit>
```

where `<unit>` is one of:

- `d` = days = 86,400 seconds
- `h` = hours = 3,600 seconds
- `m` = minutes = 60 seconds
- `s` = seconds = 1 second

Examples:

- `"2d3h4m5s"` returns `183845`
- `"1h 30m"` returns `5400`
- `"2h5s"` returns `7205`

## Behavioral requirements

1. `text` must be a `str`.
   - If `text` is not a `str`, raise `TypeError`.

2. Leading and trailing whitespace is allowed.

3. Whitespace is allowed between components.
   - Example: `"1h 30m"` is valid.

4. Whitespace is not allowed between the integer and its unit.
   - Example: `"1 h"` is invalid and must raise `ValueError`.

5. The input must contain at least one component.
   - The empty string `""` and whitespace-only strings are invalid and must raise `ValueError`.

6. Units must appear in descending order: `d`, then `h`, then `m`, then `s`.
   - Units may be skipped.
   - `"2h5s"` is valid.
   - `"30m1h"` is invalid and must raise `ValueError`.

7. Each unit may appear at most once.
   - `"1h2h"` is invalid and must raise `ValueError`.

8. Component amounts are unsigned decimal integers containing one or more digits.
   - Zero is allowed.
   - `"0d0h0m0s"` is valid and returns `0`.
   - Negative numbers, plus signs, decimal numbers, and missing numbers are invalid and must raise `ValueError`.

9. Units are lowercase only.
   - Uppercase units or unknown unit letters are invalid and must raise `ValueError`.

10. The whole input string must be consumed by valid components and allowed whitespace.
    - Trailing numbers, missing units, or any other extra characters are invalid and must raise `ValueError`.
