import pytest
from datetime import date, datetime

from solution import add_business_days


def test_zero_days_returns_start_even_when_non_business_day():
    start = date(2024, 1, 6)  # Saturday
    assert add_business_days(start, 0, holidays={start}) == start


def test_positive_days_skip_weekend():
    assert add_business_days(date(2024, 1, 5), 1) == date(2024, 1, 8)


def test_positive_days_skip_weekday_holiday():
    holidays = {date(2024, 1, 2)}
    assert add_business_days(date(2024, 1, 1), 1, holidays) == date(2024, 1, 3)


def test_positive_days_skip_multiple_holidays_and_weekend():
    holidays = {date(2024, 12, 25), date(2024, 12, 26)}
    assert add_business_days(date(2024, 12, 23), 4, holidays) == date(2024, 12, 31)


def test_negative_days_skip_weekend():
    assert add_business_days(date(2024, 1, 8), -1) == date(2024, 1, 5)


def test_negative_days_skip_weekday_holiday():
    holidays = {date(2024, 1, 2)}
    assert add_business_days(date(2024, 1, 3), -1, holidays) == date(2024, 1, 1)


def test_start_date_is_not_counted_when_it_is_business_day():
    assert add_business_days(date(2024, 1, 1), 1) == date(2024, 1, 2)


def test_holidays_on_weekends_have_no_extra_effect():
    holidays = {date(2024, 1, 6), date(2024, 1, 7)}
    assert add_business_days(date(2024, 1, 5), 1, holidays) == date(2024, 1, 8)


def test_invalid_start_type_raises_type_error():
    with pytest.raises(TypeError):
        add_business_days(datetime(2024, 1, 1, 12, 0), 1)


def test_invalid_days_type_raises_type_error():
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 1), True)


def test_non_iterable_holidays_raises_type_error():
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 1), 1, holidays=123)


def test_invalid_holiday_item_type_raises_type_error():
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 1), 1, holidays=[datetime(2024, 1, 2, 9, 0)])
