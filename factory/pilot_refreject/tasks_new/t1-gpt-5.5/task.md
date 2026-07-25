# Task: Business day date offset

Implement a function that moves a calendar date forward or backward by a specified number of business days.

## Signature

```python
from datetime import date
from typing import Iterable

def business_day_offset(
    start_date: date,
    offset: int,
    holidays: Iterable[date] | None = None
) -> date:
    ...
```

## Behavioral requirements

- A **business day** is any Monday through Friday date that is not present in `holidays`.
- Saturday and Sunday are never business days.
- `holidays` may be `None` or any iterable of `datetime.date` objects.
- Duplicate holidays must have no additional effect.
- Holidays that fall on weekends must not be double-counted; weekends are skipped regardless of whether they are listed as holidays.
- For a positive `offset`, return the date that is exactly `offset` business days after `start_date`.
  - The `start_date` itself is not counted.
  - Only dates after `start_date` are considered.
- For a negative `offset`, return the date that is exactly `abs(offset)` business days before `start_date`.
  - The `start_date` itself is not counted.
  - Only dates before `start_date` are considered.
- For `offset == 0`, return `start_date` unchanged, even if it is a weekend or holiday.
- If `start_date` is itself a weekend or holiday, counting still begins from the next or previous calendar day depending on the sign of `offset`; do not first adjust `start_date` to a business day.

## Invalid input behavior

Raise `TypeError` in each of the following cases:

- `start_date` is not exactly a `datetime.date` instance.
  - A `datetime.datetime` instance is invalid.
- `offset` is not an `int`.
  - A `bool` value is invalid, even though `bool` is a subclass of `int`.
- `holidays` is not `None` and is not iterable.
- Any item in `holidays` is not exactly a `datetime.date` instance.
  - A `datetime.datetime` instance is invalid as a holiday.

All arguments should be validated before computing the result.
