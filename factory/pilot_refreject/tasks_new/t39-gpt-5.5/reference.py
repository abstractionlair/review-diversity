from __future__ import annotations

from collections.abc import Iterable as _Iterable
from datetime import date as _date
from datetime import datetime as _datetime
from datetime import timedelta as _timedelta

__all__ = ["add_business_days"]


def _is_plain_date(value: object) -> bool:
    return isinstance(value, _date) and not isinstance(value, _datetime)


def add_business_days(
    start: _date,
    days: int,
    holidays: _Iterable[_date] = (),
) -> _date:
    if not _is_plain_date(start):
        raise TypeError("start must be a datetime.date, not datetime.datetime")

    if not isinstance(days, int) or isinstance(days, bool):
        raise TypeError("days must be an int, not bool")

    try:
        holiday_iter = iter(holidays)
    except TypeError as exc:
        raise TypeError("holidays must be iterable") from exc

    holiday_set: set[_date] = set()
    for holiday in holiday_iter:
        if not _is_plain_date(holiday):
            raise TypeError("each holiday must be a datetime.date, not datetime.datetime")
        holiday_set.add(holiday)

    def is_business_day(current: _date) -> bool:
        return current.weekday() < 5 and current not in holiday_set

    if days == 0:
        current = start
        while not is_business_day(current):
            current += _timedelta(days=1)
        return current

    step = 1 if days > 0 else -1
    remaining = abs(days)
    current = start

    while remaining:
        current += _timedelta(days=step)
        if is_business_day(current):
            remaining -= 1

    return current
