import datetime as _datetime

__all__ = ["add_business_days"]


def add_business_days(start: _datetime.date, days: int, holidays=()) -> _datetime.date:
    if not isinstance(start, _datetime.date):
        raise TypeError("start must be a datetime.date instance")

    if isinstance(days, bool) or not isinstance(days, int):
        raise TypeError("days must be an int, but not bool")

    try:
        holiday_set = set()
        for holiday in holidays:
            if not isinstance(holiday, _datetime.date):
                raise TypeError("all holidays must be datetime.date instances")
            holiday_set.add(holiday)
    except TypeError as exc:
        if "holidays" in str(exc):
            raise
        raise TypeError("holidays must be an iterable of datetime.date instances") from None

    if days == 0:
        return start

    direction = 1 if days > 0 else -1
    remaining = abs(days)
    current = start
    one_day = _datetime.timedelta(days=direction)

    while remaining:
        current += one_day
        if current.weekday() < 5 and current not in holiday_set:
            remaining -= 1

    return current
