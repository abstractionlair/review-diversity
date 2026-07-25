# Task: Add Business Days

Implement a function that moves a calendar date forward or backward by a given number of business days.

## Required signature

```python
from datetime import date

def add_business_days(start_date: date, days: int, holidays: set[date] | None = None) -> date:
    ...
```

## Behavioral requirements

- A business day is any Monday through Friday date that is not present in `holidays`.
- Saturday and Sunday are never business days.
- `holidays=None` must be treated the same as an empty holiday set.
- Holiday dates that fall on weekends do not change weekend handling; weekends are already non-business days.
- The `start_date` itself is never counted when `days` is nonzero.
  - If `days > 0`, count business days strictly after `start_date`, moving forward one calendar day at a time.
  - If `days < 0`, count business days strictly before `start_date`, moving backward one calendar day at a time.
- If `days == 0`, return `start_date` unchanged, even if it is a weekend or holiday.
- The function must not mutate the supplied `holidays` set.
- Return the resulting `datetime.date`.

## Input validation and errors

Raise `TypeError` if any input is invalid:

- `start_date` must be exactly a `datetime.date` instance.
  - `datetime.datetime` instances are invalid, even though they subclass `datetime.date`.
- `days` must be exactly an `int`.
  - `bool` is invalid.
- `holidays` must be either `None` or exactly a `set`.
- Every element of `holidays`, when provided, must be exactly a `datetime.date`.
  - `datetime.datetime` holiday values are invalid.
