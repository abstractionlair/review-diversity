import datetime as _dt


def _is_plain_date(value):
    return isinstance(value, _dt.date) and not isinstance(value, _dt.datetime)


def add_business_days(start: _dt.date, days: int, holidays=()) -> _dt.date:
    if not _is_plain_date(start):
        raise TypeError("start must be a datetime.date, but not datetime.datetime")

    if not isinstance(days, int) or isinstance(days, bool):
        raise TypeError("days must be an int, but not bool")

    try:
        holiday_set = set(holidays)
    except TypeError as exc:
        raise TypeError("holidays must be iterable") from exc

    for holiday in holiday_set:
        if not _is_plain_date(holiday):
            raise TypeError(
                "each holiday must be a datetime.date, but not datetime.datetime"
            )

    if days == 0:
        return start

    step = 1 if days > 0 else -1
    remaining = abs(days)
    current = start
    one_day = _dt.timedelta(days=step)

    while remaining:
        current += one_day
        if current.weekday() < 5 and current not in holiday_set:
            remaining -= 1

    return current
