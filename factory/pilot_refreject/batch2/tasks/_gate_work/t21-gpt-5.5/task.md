# Task: Add business days to a date

Implement the following function in Python:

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

## Behavioral requirements

- A **business day** is a calendar date that is:
  - Monday through Friday, and
  - not present in `holidays`.

- The function returns the date reached by moving `days` business days from `start`.

- The `start` date itself is **not counted** when moving forward or backward.
  - For example, adding `1` business day to a Friday returns the following Monday unless that Monday is a holiday.
  - If `start` itself is a holiday or weekend, it is still not counted; counting begins with the next or previous calendar day depending on the sign of `days`.

- If `days` is positive:
  - Move forward one calendar day at a time.
  - Count only business days.
  - Stop when exactly `days` business days have been counted.

- If `days` is negative:
  - Move backward one calendar day at a time.
  - Count only business days.
  - Stop when exactly `abs(days)` business days have been counted.

- If `days == 0`, return `start` unchanged, even if `start` is a weekend or holiday.

- Weekend dates listed in `holidays` do not have any additional effect; weekends are already non-business days.

- Duplicate dates in `holidays` have no additional effect.

## Input validation

- `start` must be a `datetime.date` instance, but not a `datetime.datetime` instance.
  - Otherwise, raise `TypeError`.

- `days` must be an `int`, but not a `bool`.
  - Otherwise, raise `TypeError`.

- `holidays` must be iterable.
  - If it is not iterable, raise `TypeError`.

- Every item yielded by `holidays` must be a `datetime.date` instance, but not a `datetime.datetime` instance.
  - Otherwise, raise `TypeError`.

## Return type

Return a `datetime.date`.
