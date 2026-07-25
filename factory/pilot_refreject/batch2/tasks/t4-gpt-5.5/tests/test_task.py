import pytest
from datetime import date, datetime

from solution import add_business_days


def test_zero_days_returns_start_even_when_not_business_day():
    assert add_business_days(date(2024, 1, 6), 0) == date(2024, 1, 6)
    assert add_business_days(date(2024, 1, 1), 0, {date(2024, 1, 1)}) == date(2024, 1, 1)


def test_positive_days_skip_weekends_with_default_holidays():
    assert add_business_days(date(2024, 1, 5), 1) == date(2024, 1, 8)


def test_negative_days_skip_weekends_with_default_holidays():
    assert add_business_days(date(2024, 1, 8), -1) == date(2024, 1, 5)


def test_positive_days_skip_weekday_holidays():
    holidays = {date(2024, 5, 21)}
    assert add_business_days(date(2024, 5, 20), 1, holidays) == date(2024, 5, 22)


def test_negative_days_skip_weekday_holidays():
    holidays = {date(2024, 5, 21)}
    assert add_business_days(date(2024, 5, 22), -1, holidays) == date(2024, 5, 20)


def test_multiple_positive_days_across_weekend_and_holiday():
    holidays = {date(2024, 1, 1)}
    assert add_business_days(date(2023, 12, 29), 3, holidays) == date(2024, 1, 4)


def test_start_date_is_not_counted_when_business_day():
    assert add_business_days(date(2024, 5, 20), 1) == date(2024, 5, 21)


def test_holiday_on_weekend_does_not_change_result():
    holidays = {date(2024, 1, 6)}
    assert add_business_days(date(2024, 1, 5), 1, holidays) == date(2024, 1, 8)


def test_holidays_set_is_not_mutated():
    holidays = {date(2024, 5, 21)}
    original = set(holidays)
    add_business_days(date(2024, 5, 20), 2, holidays)
    assert holidays == original


def test_invalid_start_date_type_raises_type_error():
    with pytest.raises(TypeError):
        add_business_days("2024-01-01", 1)


def test_datetime_start_date_is_invalid():
    with pytest.raises(TypeError):
        add_business_days(datetime(2024, 1, 1, 12, 0), 1)


def test_invalid_days_type_raises_type_error():
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 1), 1.5)

    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 1), True)


def test_invalid_holidays_container_type_raises_type_error():
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 1), 1, [date(2024, 1, 2)])


def test_invalid_holiday_member_type_raises_type_error():
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 1), 1, {datetime(2024, 1, 2, 9, 0)})
