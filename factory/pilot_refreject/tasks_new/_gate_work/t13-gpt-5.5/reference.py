from datetime import date as _date
from datetime import datetime as _datetime
from datetime import timedelta as _timedelta

__all__ = ["add_business_days"]


def add_business_days(start: _date, days: int) -> _date:
    if not isinstance(start, _date) or isinstance(start, _datetime):
        raise TypeError("start must be a datetime.date, not datetime.datetime")
    if type(days) is not int:
        raise TypeError("days must be an int")

    if days == 0:
        return start

    step = 1 if days > 0 else -1
    remaining = abs(days)
    current = start
    delta = _timedelta(days=step)

    while remaining:
        current += delta
        if current.weekday() < 5:
            remaining -= 1

    return current
