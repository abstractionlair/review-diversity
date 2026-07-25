import datetime as _dt

__all__ = ["add_business_days"]


def _is_plain_date(value):
    return isinstance(value, _dt.date) and not isinstance(value, _dt.datetime)


def _normalize_holidays(holidays):
    if holidays is None:
        return set()

    try:
        iterator = iter(holidays)
    except TypeError as exc:
        raise TypeError("holidays must be None or an iterable of datetime.date values") from exc

    normalized = set()
    for holiday in iterator:
        if not _is_plain_date(holiday):
            raise TypeError("each holiday must be a datetime.date, not datetime.datetime")
        normalized.add(holiday)
    return normalized


def add_business_days(start_date: _dt.date, offset: int, holidays=None) -> _dt.date:
    if not _is_plain_date(start_date):
        raise TypeError("start_date must be a datetime.date, not datetime.datetime")

    if not isinstance(offset, int) or isinstance(offset, bool):
        raise TypeError("offset must be an int, not bool")

    holiday_set = _normalize_holidays(holidays)

    if offset == 0:
        return start_date

    step = 1 if offset > 0 else -1
    remaining = abs(offset)
    current = start_date

    while remaining:
        current += _dt.timedelta(days=step)
        is_weekday = current.weekday() < 5
        if is_weekday and current not in holiday_set:
            remaining -= 1

    return current
