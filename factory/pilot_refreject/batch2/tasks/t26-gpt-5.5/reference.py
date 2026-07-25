from __future__ import annotations

import datetime as _datetime

__all__ = ["add_business_days"]


def _is_plain_date(value: object) -> bool:
    return isinstance(value, _datetime.date) and not isinstance(value, _datetime.datetime)


def _validate_holidays(holidays: object) -> set[_datetime.date]:
    if holidays is None:
        return set()

    validated: set[_datetime.date] = set()
    try:
        iterator = iter(holidays)
    except TypeError as exc:
        raise TypeError("holidays must be None or an iterable of datetime.date values") from exc

    for holiday in iterator:
        if not _is_plain_date(holiday):
            raise TypeError("each holiday must be a plain datetime.date")
        validated.add(holiday)

    return validated


def _is_business_day(day: _datetime.date, holidays: set[_datetime.date]) -> bool:
    return day.weekday() < 5 and day not in holidays


def add_business_days(
    start_date: _datetime.date,
    days: int,
    holidays=None,
) -> _datetime.date:
    if not _is_plain_date(start_date):
        raise TypeError("start_date must be a plain datetime.date")

    if not isinstance(days, int) or isinstance(days, bool):
        raise TypeError("days must be an int and must not be a bool")

    holiday_set = _validate_holidays(holidays)

    if days == 0:
        return start_date

    direction = 1 if days > 0 else -1
    remaining = abs(days)
    current = start_date
    one_day = _datetime.timedelta(days=direction)

    while remaining:
        current = current + one_day
        if _is_business_day(current, holiday_set):
            remaining -= 1

    return current
