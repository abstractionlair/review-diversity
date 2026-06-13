# Task: Business day date offset

Implement a function that moves forward or backward by a number of business days, optionally accounting for holidays.

## Required signature

```python
import datetime
from collections.abc import Iterable

def business_day_offset(
    start: datetime.date,
    offset: int,
    holidays: Iterable[datetime.date] | None = None,
) -> datetime.date:
    ...
```

## Behavioral requirements

- A business day is any Monday through Friday date that is not present in `holidays`.
- Saturdays and Sundays are never business days.
- `holidays` may be `None`, meaning there are no holidays.
- If `holidays` contains duplicate dates, duplicates must have no additional effect.
- For nonzero offsets, counting starts with the calendar day after `start` when moving forward, or the calendar day before `start` when moving backward.
  - Example: with no holidays, offset `1` from a Friday returns the following Monday.
  - Example: with no holidays, offset `-1` from a Monday returns the previous Friday.
- If `offset > 0`, return the date that is exactly `offset` business days after `start`.
- If `offset < 0`, return the date that is exactly `abs(offset)` business days before `start`.
- If `offset == 0`:
  - Return `start` itself if it is a business day.
  - Otherwise, roll forward to the next business day after `start`.
- If `start` itself is a weekend or holiday and `offset` is nonzero, it is not counted; movement still begins from the adjacent calendar day in the direction of travel.
- Holidays must be skipped in both forward and backward movement.
- A holiday that falls on a weekend does not make any extra day a holiday.

## Error behavior

Raise `TypeError` in each of the following cases:

- `start` is not a `datetime.date`.
- `start` is a `datetime.datetime`; datetimes must not be accepted as dates.
- `offset` is not an `int`.
- `offset` is a `bool`; booleans must not be accepted as integer offsets.
- `holidays` is not `None` and is not iterable.
- Any item in `holidays` is not a `datetime.date`.
- Any item in `holidays` is a `datetime.datetime`; datetimes must not be accepted as holiday dates.
