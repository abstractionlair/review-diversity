def business_day_offset(start, offset, holidays=None):
    from datetime import date, datetime, timedelta

    def is_plain_date(value):
        return isinstance(value, date) and not isinstance(value, datetime)

    if not is_plain_date(start):
        raise TypeError("start must be a datetime.date, not a datetime.datetime")

    if not isinstance(offset, int) or isinstance(offset, bool):
        raise TypeError("offset must be an int, not a bool")

    holiday_set = set()
    if holidays is not None:
        try:
            holiday_iterator = iter(holidays)
        except TypeError:
            raise TypeError("holidays must be None or an iterable of dates") from None

        for holiday in holiday_iterator:
            if not is_plain_date(holiday):
                raise TypeError("each holiday must be a datetime.date, not a datetime.datetime")
            holiday_set.add(holiday)

    one_day = timedelta(days=1)

    def is_business_day(day):
        return day.weekday() < 5 and day not in holiday_set

    if offset == 0:
        current = start
        while not is_business_day(current):
            current += one_day
        return current

    step = one_day if offset > 0 else -one_day
    remaining = abs(offset)
    current = start

    while remaining:
        current += step
        if is_business_day(current):
            remaining -= 1

    return current
