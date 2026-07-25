# Task: Add business days to a date

Implement the following function in `solution.py`:

```python
import datetime
from collections.abc import Iterable

def add_business_days(
    start: datetime.date,
    days: int,
    holidays: Iterable[datetime.date] = (),
) -> datetime.date:
    ...
```

## Purpose

Return the calendar date reached by moving a given number of business days forward or backward from `start`.

A business day is any Monday through Friday that is not listed in `holidays`.

## Behavioral requirements

- `start` must be a `datetime.date` instance.
- `days` must be an `int`.
  - `bool` values are not valid for `days`, even though `bool` is a subclass of `int`.
- `holidays` must be an iterable of `datetime.date` instances.
- Raise `TypeError` for invalid argument types:
  - if `start` is not a `datetime.date`;
  - if `days` is not an `int` or is a `bool`;
  - if `holidays` is not iterable;
  - if any item in `holidays` is not a `datetime.date`.
- The return value must be a `datetime.date`.

Date-counting rules:

- The `start` date itself is never counted as a business day.
- If `days == 0`, return `start` unchanged, even if `start` is a weekend or holiday.
- If `days > 0`, move forward one calendar day at a time and count only business days until exactly `days` business days have been counted.
- If `days < 0`, move backward one calendar day at a time and count only business days until exactly `abs(days)` business days have been counted.
- Saturdays and Sundays are never business days.
- Dates included in `holidays` are not business days.
- A holiday that falls on a weekend has no additional effect beyond that weekend day already being non-business.
- If `start` itself is a weekend or holiday, do not adjust it first; begin counting from the next calendar day for positive `days`, or the previous calendar day for negative `days`.
- An empty `holidays` iterable is allowed.
