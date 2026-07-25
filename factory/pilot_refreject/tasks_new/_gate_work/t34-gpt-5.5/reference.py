import datetime as _dt

__all__ = ["add_business_days"]


def add_business_days(
    start_date: _dt.date,
    days: int,
    holidays: set[_dt.date] | None = None,
) -> _dt.date:
    if type(start_date) is not _dt.date:
        raise TypeError("start_date must be exactly a datetime.date object")

    if type(days) is not int:
        raise TypeError("days must be an int, excluding bool")

    if holidays is None:
        holiday_set: set[_dt.date] = set()
    else:
        if not isinstance(holidays, set):
            raise TypeError("holidays must be None or a set of datetime.date objects")
        for holiday in holidays:
            if type(holiday) is not _dt.date:
                raise TypeError("each holiday must be exactly a datetime.date object")
        holiday_set = holidays

    if days == 0:
        return start_date

    def is_business_day(candidate: _dt.date) -> bool:
        return candidate.weekday() < 5 and candidate not in holiday_set

    step = 1 if days > 0 else -1
    remaining = abs(days)
    current = start_date

    while remaining:
        current = current + _dt.timedelta(days=step)
        if is_business_day(current):
            remaining -= 1

    return current
