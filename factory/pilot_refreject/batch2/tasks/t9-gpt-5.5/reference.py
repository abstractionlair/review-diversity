import datetime as _datetime

__all__ = ["add_business_days"]


def _is_valid_date(value):
    return isinstance(value, _datetime.date) and not isinstance(value, _datetime.datetime)


def _validate_inputs(start_date, offset, holidays):
    if not _is_valid_date(start_date):
        raise TypeError("start_date must be a datetime.date, not a datetime.datetime")

    if isinstance(offset, bool) or not isinstance(offset, int):
        raise TypeError("offset must be an int, not a bool")

    if holidays is None:
        return set()

    if not isinstance(holidays, set):
        raise TypeError("holidays must be None or a set of datetime.date values")

    for holiday in holidays:
        if not _is_valid_date(holiday):
            raise TypeError("each holiday must be a datetime.date, not a datetime.datetime")

    return holidays


def _is_business_day(day, holidays):
    return day.weekday() < 5 and day not in holidays


def add_business_days(start_date, offset, holidays=None):
    holidays = _validate_inputs(start_date, offset, holidays)

    if offset == 0:
        return start_date

    step = 1 if offset > 0 else -1
    remaining = abs(offset)
    current = start_date
    one_day = _datetime.timedelta(days=step)

    while remaining:
        current += one_day
        if _is_business_day(current, holidays):
            remaining -= 1

    return current
