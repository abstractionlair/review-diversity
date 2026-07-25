from datetime import date as _date, datetime as _datetime, timedelta as _timedelta

__all__ = ["add_business_days"]


def add_business_days(start: _date, days: int, holidays=None) -> _date:
    if type(start) is not _date:
        raise TypeError("start must be a datetime.date instance, not datetime.datetime")

    if type(days) is not int:
        raise TypeError("days must be an int, not bool or another type")

    if holidays is None:
        holiday_set = set()
    else:
        try:
            holiday_set = set(holidays)
        except TypeError as exc:
            raise TypeError("holidays must be None or an iterable of datetime.date objects") from exc

        for holiday in holiday_set:
            if type(holiday) is not _date:
                raise TypeError("each holiday must be a datetime.date instance, not datetime.datetime")

    if days == 0:
        return start

    step = 1 if days > 0 else -1
    remaining = abs(days)
    current = start
    one_day = _timedelta(days=step)

    while remaining:
        current += one_day
        if current.weekday() < 5 and current not in holiday_set:
            remaining -= 1

    return current
