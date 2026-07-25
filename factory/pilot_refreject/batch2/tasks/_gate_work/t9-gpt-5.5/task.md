# Task: Add business days to a date

Implement the following function in `solution.py`:

```python
import datetime

def add_business_days(
    start_date: datetime.date,
    offset: int,
    holidays: set[datetime.date] | None = None,
) -> datetime.date:
    ...
```

The function returns the calendar date reached by moving forward or backward by a number of business days.

## Behavioral requirements

- A business day is any Monday through Friday date that is not present in `holidays`.
- Saturday and Sunday are never business days.
- `holidays=None` means there are no holidays.
- An empty holiday set also means there are no holidays.
- Holidays that fall on Saturday or Sunday have no additional effect, because those days are already non-business days.
- `offset` may be positive, negative, or zero.
- The `start_date` itself is never counted as a business day for the purpose of applying `offset`.
  - For example, moving `+1` from a Friday returns the following Monday unless that Monday is a holiday.
  - Moving `-1` from a Monday returns the previous Friday unless that Friday is a holiday.
- If `offset == 0`, return `start_date` unchanged, even if `start_date` is a weekend or holiday.
- If `start_date` is itself a weekend or holiday and `offset` is nonzero, begin counting from the next calendar day in the direction of travel.
  - For example, moving `+1` from a Saturday returns the next business day after that Saturday.
  - Moving `-1` from a Sunday returns the previous business day before that Sunday.
- When moving forward, skip all weekends and holidays until the requested number of business days has been counted.
- When moving backward, skip all weekends and holidays until the requested number of business days has been counted.

## Error behavior

Raise `TypeError` in each of these cases:

- `start_date` is not a `datetime.date`.
- `start_date` is a `datetime.datetime`; datetimes must be rejected even though `datetime.datetime` is a subclass of `datetime.date`.
- `offset` is not an `int`.
- `offset` is a `bool`; booleans must be rejected even though `bool` is a subclass of `int`.
- `holidays` is neither `None` nor a `set`.
- Any member of `holidays` is not a `datetime.date`.
- Any member of `holidays` is a `datetime.datetime`; datetimes in the holiday set must be rejected.
