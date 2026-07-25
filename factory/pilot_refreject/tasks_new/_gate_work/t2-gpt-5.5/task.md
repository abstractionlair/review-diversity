# Task: Add calendar months to an ISO date

Implement a function:

```python
def add_months(date_string: str, months: int) -> str:
    ...
```

The function returns the calendar date obtained by adding `months` months to `date_string`.

## Behavioral requirements

- `date_string` must be a string in the exact format `"YYYY-MM-DD"`:
  - exactly 10 characters long,
  - hyphens at positions 4 and 7,
  - four decimal digits for the year, two for the month, and two for the day.
- The date must be a valid Gregorian calendar date with year from `0001` through `9999`.
  - Invalid dates such as `"2023-02-29"` or year `"0000"` are rejected.
  - Non-zero-padded dates such as `"2023-1-05"` are rejected.
- `months` must be an `int`.
  - `bool` values are not accepted, even though `bool` is a subclass of `int`.
- Positive, zero, and negative month offsets are supported.
- Adding months preserves the original day of month when that day exists in the target month.
  - Example: `"2023-05-10"` plus `2` months is `"2023-07-10"`.
- If the original day does not exist in the target month, clamp the day to the last day of the target month.
  - Example: `"2023-01-31"` plus `1` month is `"2023-02-28"`.
  - Example: `"2024-01-31"` plus `1` month is `"2024-02-29"`.
- Month addition is computed directly from the original date, not by applying one-month steps repeatedly.
  - Example: `"2023-01-31"` plus `2` months is `"2023-03-31"`, not `"2023-03-28"`.
- The result must also have a year from `0001` through `9999`.
- Return the result as an exact zero-padded `"YYYY-MM-DD"` string.

## Error behavior

- Raise `TypeError` if `date_string` is not a `str`.
- Raise `TypeError` if `months` is not an `int`, or if `months` is a `bool`.
- Raise `ValueError` if `date_string` is not in the exact required format.
- Raise `ValueError` if `date_string` is in the required format but is not a valid Gregorian date.
- Raise `ValueError` if adding `months` would produce a date with a year outside `0001` through `9999`.
