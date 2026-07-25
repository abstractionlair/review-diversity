# Task: Add business days to a date

Implement a function named `add_business_days` that moves forward or backward by a number of business days.

```python
from datetime import date
from collections.abc import Iterable

def add_business_days(start: date, days: int, holidays: Iterable[date] = ()) -> date:
    ...
```

## Behavioral requirements

- A business day is any Monday through Friday date that is not present in `holidays`.
- Saturdays and Sundays are never business days.
- `holidays` may be any iterable of `datetime.date` objects.
- Duplicate holiday dates must have no additional effect.
- Holiday dates that fall on weekends are allowed; they do not change the fact that weekends are non-business days.
- When `days` is positive:
  - Move forward one calendar day at a time.
  - Count only business days.
  - The `start` date itself is not counted, even if it is a business day.
- When `days` is negative:
  - Move backward one calendar day at a time.
  - Count only business days.
  - The `start` date itself is not counted, even if it is a business day.
- When `days` is `0`:
  - Return `start` if `start` is a business day.
  - Otherwise, move forward until the next business day and return that date.
- The function must handle month and year boundaries normally according to the Gregorian calendar used by `datetime.date`.

## Error behavior

Raise `TypeError` if:

- `start` is not a `datetime.date` instance.
- `start` is a `datetime.datetime` instance.
- `days` is not an `int`.
- `days` is a `bool`.
- `holidays` is not iterable.
- Any item in `holidays` is not a `datetime.date` instance.
- Any item in `holidays` is a `datetime.datetime` instance.
