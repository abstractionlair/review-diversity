import datetime as dt

import pytest

from solution import add_business_days


def test_zero_days_returns_start_even_on_weekend():
    start = dt.date(2024, 6, 1)  # Saturday
    assert add_business_days(start, 0) == start


def test_positive_days_skip_weekend():
    assert add_business_days(dt.date(2024, 5, 31), 1) == dt.date(2024, 6, 3)


def test_negative_days_skip_weekend():
    assert add_business_days(dt.date(2024, 6, 3), -1) == dt.date(2024, 5, 31)


def test_multiple_positive_business_days_across_weekend():
    assert add_business_days(dt.date(2024, 6, 6), 3) == dt.date(2024, 6, 11)


def test_holiday_is_skipped_when_moving_forward():
    holidays = [dt.date(2024, 7, 4)]
    assert add_business_days(dt.date(2024, 7, 3), 1, holidays) == dt.date(2024, 7, 5)


def test_holiday_is_skipped_when_moving_backward():
    holidays = [dt.date(2024, 7, 4)]
    assert add_business_days(dt.date(2024, 7, 5), -1, holidays) == dt.date(2024, 7, 3)


def test_start_date_is_not_counted_even_if_holiday():
    holidays = [dt.date(2024, 7, 4)]
    assert add_business_days(dt.date(2024, 7, 4), 1, holidays) == dt.date(2024, 7, 5)


def test_weekend_holiday_and_duplicates_have_no_extra_effect():
    holidays = [
        dt.date(2024, 6, 1),  # Saturday
        dt.date(2024, 6, 1),
        dt.date(2024, 6, 2),  # Sunday
    ]
    assert add_business_days(dt.date(2024, 5, 31), 1, holidays) == dt.date(2024, 6, 3)


def test_rejects_datetime_start():
    with pytest.raises(TypeError):
        add_business_days(dt.datetime(2024, 6, 3, 12, 0), 1)


def test_rejects_bool_days():
    with pytest.raises(TypeError):
        add_business_days(dt.date(2024, 6, 3), True)


def test_rejects_non_iterable_holidays():
    with pytest.raises(TypeError):
        add_business_days(dt.date(2024, 6, 3), 1, None)


def test_rejects_datetime_holiday_item():
    holidays = [dt.datetime(2024, 7, 4, 9, 0)]
    with pytest.raises(TypeError):
        add_business_days(dt.date(2024, 7, 3), 1, holidays)
