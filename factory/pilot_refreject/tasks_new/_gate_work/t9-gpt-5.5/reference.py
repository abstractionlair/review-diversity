import datetime

__all__ = ["add_business_days"]


def _is_plain_date(value):
    return isinstance(value, datetime.date) and not isinstance(value, datetime.datetime)


def add_business_days(start, days, holidays=None):
    if not _is_plain_date(start):
        raise TypeError("start must be a datetime.date, not datetime.datetime")

    if not isinstance(days, int) or isinstance(days, bool):
        raise TypeError("days must be an int, not bool")

    if holidays is None:
        holiday_set = set()
    else:
        try:
            holiday_items = list(holidays)
        except TypeError as exc:
            raise TypeError("holidays must be None or an iterable of datetime.date objects") from exc

        holiday_set = set()
        for holiday in holiday_items:
            if not _is_plain_date(holiday):
                raise TypeError("holiday items must be datetime.date objects, not datetime.datetime")
            holiday_set.add(holiday)

    if days == 0:
        return start

    step = 1 if days > 0 else -1
    remaining = abs(days)
    current = start

    while remaining:
        current += datetime.timedelta(days=step)
        if current.weekday() < 5 and current not in holiday_set:
            remaining -= 1

    return current
