# Task: Add business days to a date

Implement the following function in Python:

```python
from datetime import date

def add_business_days(
    start_date: date,
    days: int,
    holidays: set[date] | None = None,
) -> date:
    ...
```

The function returns the calendar date reached by moving a given number of business days forward or backward from `start_date`.

A business day is any Monday through Friday that is not present in `holidays`.

## Behavioral requirements

- `start_date` must be exactly a `datetime.date` object, not a `datetime.datetime` object or any other type.
  - Raise `TypeError` if this requirement is not met.
- `days` must be an `int`, but `bool` is not accepted even though `bool` is a subclass of `int`.
  - Raise `TypeError` if this requirement is not met.
- `holidays` must be either `None` or a `set`.
  - Raise `TypeError` if `holidays` is any other type.
- Every member of `holidays`, when provided, must be exactly a `datetime.date` object, not a `datetime.datetime` object or any other type.
  - Raise `TypeError` if any holiday member is invalid.
- If `holidays` is `None`, treat it as an empty set.
- The input `holidays` set must not be mutated.
- Counting business days excludes `start_date` itself.
  - For example, adding 1 business day to a Monday returns Tuesday, unless Tuesday is not a business day.
- If `days` is positive, move forward one calendar day at a time and count only business days.
- If `days` is negative, move backward one calendar day at a time and count only business days.
- If `days` is zero, return `start_date` unchanged, even if `start_date` is a weekend or holiday.
- If `start_date` is itself a weekend or holiday and `days` is nonzero, do not first adjust `start_date`; begin counting from the next or previous calendar day.
- Weekends are always non-business days.
- Holidays that fall on weekends do not create any additional skipped weekdays; there is no “observed holiday” behavior.
- The function must work correctly across weekends, holidays, month boundaries, and year boundaries.
