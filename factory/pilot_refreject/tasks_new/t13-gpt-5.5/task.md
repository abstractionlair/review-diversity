# Task: Add business days to a date

Implement the following function in `solution.py`:

```python
from datetime import date

def add_business_days(start: date, days: int) -> date:
    ...
```

The function returns the calendar date reached by moving a given number of business days forward or backward from `start`.

## Behavioral requirements

- A business day is Monday through Friday.
- Saturday and Sunday are not business days.
- Holidays are not considered; for example, January 1 counts as a business day if it falls on a weekday.
- The `start` date itself is never counted as one of the business days moved.
  - For example, moving `1` business day from a Friday returns the following Monday.
- If `days` is positive:
  - Move forward through calendar dates.
  - Count only dates that fall on Monday through Friday.
  - Return the date on which the `days`-th counted business day occurs.
- If `days` is negative:
  - Move backward through calendar dates.
  - Count only dates that fall on Monday through Friday.
  - Return the date on which the `abs(days)`-th counted business day occurs.
- If `days` is `0`, return `start` unchanged, even if `start` is a Saturday or Sunday.
- If `start` is on a weekend:
  - With a positive `days` value, the following Monday may be counted as the first business day.
  - With a negative `days` value, the preceding Friday may be counted as the first business day.
- Calendar behavior must follow `datetime.date`, including month boundaries, year boundaries, and leap days.
- Invalid input handling:
  - `start` must be a `datetime.date` instance.
  - `datetime.datetime` values are not accepted for `start`.
  - `days` must be an `int`.
  - `bool` values are not accepted for `days`, even though `bool` is a subclass of `int`.
  - For any invalid input, raise `TypeError`.
