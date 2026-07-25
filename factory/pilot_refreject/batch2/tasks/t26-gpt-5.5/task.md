# Task: Add business days to a date

Implement the following function in Python:

```python
import datetime
from collections.abc import Iterable

def add_business_days(
    start_date: datetime.date,
    days: int,
    holidays: Iterable[datetime.date] | None = None,
) -> datetime.date:
    ...
```

## Behavioral requirements

- A **business day** is any Monday through Friday date that is not present in `holidays`.
- Saturday and Sunday are never business days.
- `holidays=None` means there are no holidays.
- Holiday dates that fall on a weekend do not have any extra effect beyond the weekend already being non-business.
- The returned value must be a `datetime.date`.

## Counting rules

- The `start_date` itself is never counted.
- For positive `days`, move forward one calendar day at a time and count only business days until exactly `days` business days have been counted.
- For negative `days`, move backward one calendar day at a time and count only business days until exactly `abs(days)` business days have been counted.
- If `days == 0`, return `start_date` unchanged, even if `start_date` is a weekend or a holiday.
- If `start_date` is a weekend or holiday and `days` is nonzero, counting still begins from the next calendar day in the requested direction; the start date itself is skipped.

## Input validation and errors

Raise `TypeError` in each of the following cases:

- `start_date` is not a `datetime.date`.
- `start_date` is a `datetime.datetime` rather than a plain `datetime.date`.
- `days` is not an `int`.
- `days` is a `bool`.
- `holidays` is not `None` and is not iterable.
- Any item in `holidays` is not a `datetime.date`.
- Any item in `holidays` is a `datetime.datetime` rather than a plain `datetime.date`.
