# Task: Add Business Days

Implement a function named `add_business_days` that performs date arithmetic while skipping weekends and optional holidays.

## Signature

```python
import datetime
from collections.abc import Iterable

def add_business_days(
    start: datetime.date,
    days: int,
    holidays: Iterable[datetime.date] | None = None
) -> datetime.date:
    ...
```

## Behavioral requirements

- The function returns the date reached by moving `days` business days from `start`.
- A business day is any calendar date that is:
  - not a Saturday,
  - not a Sunday,
  - and not present in `holidays`.
- `holidays` may be `None`, meaning there are no holidays.
- If `days` is positive:
  - move forward one calendar day at a time;
  - count only business days;
  - `start` itself is not counted.
- If `days` is negative:
  - move backward one calendar day at a time;
  - count only business days;
  - `start` itself is not counted.
- If `days` is `0`, return `start` unchanged, even if `start` is a weekend or holiday.
- If `start` is on a weekend or holiday and `days` is nonzero, begin moving from the next or previous calendar day as appropriate; do not count `start`.
- Holidays that fall on weekends do not have any extra effect beyond that date already being non-business.
- Duplicate holiday dates, if provided, have no additional effect.
- The returned value must be a `datetime.date`.

## Error behavior

Raise `TypeError` in each of the following cases:

- `start` is not a `datetime.date`.
- `start` is a `datetime.datetime`; datetimes are not accepted even though they subclass `datetime.date`.
- `days` is not an `int`.
- `days` is a `bool`; booleans are not accepted even though they subclass `int`.
- `holidays` is not `None` and is not iterable.
- Any item in `holidays` is not a `datetime.date`.
- Any item in `holidays` is a `datetime.datetime`; datetimes are not accepted as holiday dates.

The function must not mutate the supplied `holidays` iterable or rely on it remaining available after validation.
