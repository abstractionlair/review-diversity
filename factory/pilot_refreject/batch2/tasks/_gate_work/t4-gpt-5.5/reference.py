__all__ = ["add_business_days"]


def add_business_days(start_date, days, holidays=None):
    from datetime import date, timedelta

    if type(start_date) is not date:
        raise TypeError("start_date must be exactly a datetime.date")

    if type(days) is not int:
        raise TypeError("days must be exactly an int")

    if holidays is None:
        holiday_set = set()
    else:
        if type(holidays) is not set:
            raise TypeError("holidays must be None or exactly a set")
        for holiday in holidays:
            if type(holiday) is not date:
                raise TypeError("each holiday must be exactly a datetime.date")
        holiday_set = set(holidays)

    if days == 0:
        return start_date

    step = 1 if days > 0 else -1
    remaining = abs(days)
    current = start_date
    delta = timedelta(days=step)

    while remaining:
        current = current + delta
        is_weekday = current.weekday() < 5
        is_holiday = current in holiday_set
        if is_weekday and not is_holiday:
            remaining -= 1

    return current
