from datetime import date, timedelta
from typing import Iterable

__all__ = ["business_day_offset"]


def business_day_offset(
    start_date: date,
    offset: int,
    holidays: Iterable[date] | None = None
) -> date:
    if type(start_date) is not date:
        raise TypeError("start_date must be exactly a datetime.date instance")

    if type(offset) is not int:
        raise TypeError("offset must be an int, and bool is not allowed")

    holiday_set = _validate_holidays(holidays)

    if offset == 0:
        return start_date

    step = 1 if offset > 0 else -1
    remaining = abs(offset)
    current = start_date

    while remaining:
        current += timedelta(days=step)
        if _is_business_day(current, holiday_set):
            remaining -= 1

    return current


def _validate_holidays(holidays: Iterable[date] | None) -> set[date]:
    if holidays is None:
        return set()

    try:
        iterator = iter(holidays)
    except TypeError as exc:
        raise TypeError("holidays must be None or an iterable of datetime.date objects") from exc

    result: set[date] = set()
    for holiday in iterator:
        if type(holiday) is not date:
            raise TypeError("each holiday must be exactly a datetime.date instance")
        result.add(holiday)

    return result


def _is_business_day(day: date, holidays: set[date]) -> bool:
    return day.weekday() < 5 and day not in holidays
