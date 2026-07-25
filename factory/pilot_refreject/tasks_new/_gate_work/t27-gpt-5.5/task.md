# Task: Add or subtract business days

Implement the following function in Python:

```python
from datetime import date
from typing import Iterable

def add_business_days(start: date, days: int, holidays: Iterable[date] | None = None) -> date:
    ...
```

The function returns the calendar date reached by moving forward or backward by a given number of business days from `start`.

## Behavioral requirements

1. A business day is any Monday through Friday that is not included in `holidays`.
2. Saturdays and Sundays are never business days.
3. Dates in `holidays` are not business days when they fall on Monday through Friday.
4. Holiday dates that fall on Saturday or Sunday do not have any additional effect beyond the normal weekend rule.
5. The `start` date itself is never counted as a business day.
6. If `days` is positive, move forward in time until exactly `days` business days have been counted.
7. If `days` is negative, move backward in time until exactly `abs(days)` business days have been counted.
8. If `days` is `0`, return `start` unchanged, even if `start` is a weekend or a holiday.
9. `holidays` may be `None`, in which case there are no holidays.
10. `holidays` may be any iterable containing `datetime.date` objects.
11. Input validation:
    - `start` must be a `datetime.date` instance, but not a `datetime.datetime` instance. Otherwise, raise `TypeError`.
    - `days` must be an `int`, but not a `bool`. Otherwise, raise `TypeError`.
    - `holidays` must be `None` or an iterable. Otherwise, raise `TypeError`.
    - Every item in `holidays` must be a `datetime.date` instance, but not a `datetime.datetime` instance. Otherwise, raise `TypeError`.

## Return type

Return a `datetime.date` object.
