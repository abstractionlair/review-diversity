# Task: Add business days to a date

Implement the following function in `solution.py`:

```python
import datetime
from collections.abc import Iterable

def add_business_days(
    start_date: datetime.date,
    offset: int,
    holidays: Iterable[datetime.date] | None = None,
) -> datetime.date:
    ...
```

## Behavioral requirements

- A business day is any Monday through Friday date that is not listed in `holidays`.
- `holidays=None` means there are no holidays.
- `offset` is the number of business days to move from `start_date`.
  - If `offset` is positive, move forward through calendar days.
  - If `offset` is negative, move backward through calendar days.
  - `start_date` itself is never counted as one of the moved business days.
- If `offset == 0`, return `start_date` unchanged after input validation, even if `start_date` is a weekend or holiday.
- If `start_date` is a weekend or holiday and `offset` is nonzero, do not first adjust it to a business day. Begin counting from the next calendar day for positive offsets or the previous calendar day for negative offsets.
- Weekend days must be skipped when counting in both directions.
- Holiday dates must be skipped when counting in both directions.
- Month and year boundaries must be handled normally.
- Input validation:
  - `start_date` must be a `datetime.date` instance, but not a `datetime.datetime` instance. Otherwise raise `TypeError`.
  - `offset` must be an `int`, but not a `bool`. Otherwise raise `TypeError`.
  - `holidays` must be `None` or an iterable whose elements are `datetime.date` instances, but not `datetime.datetime` instances. Otherwise raise `TypeError`.
- The returned value must be a `datetime.date`.
