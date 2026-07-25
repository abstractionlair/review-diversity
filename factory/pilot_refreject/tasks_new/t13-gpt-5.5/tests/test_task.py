from datetime import date, datetime

import pytest

from solution import add_business_days


def test_positive_counts_weekdays_excluding_start():
    assert add_business_days(date(2024, 1, 2), 3) == date(2024, 1, 5)


def test_positive_skips_weekend_after_friday():
    assert add_business_days(date(2024, 1, 5), 1) == date(2024, 1, 8)


def test_positive_from_weekend_counts_monday_as_first():
    assert add_business_days(date(2024, 1, 6), 1) == date(2024, 1, 8)


def test_multiple_weeks_positive():
    assert add_business_days(date(2024, 1, 1), 10) == date(2024, 1, 15)


def test_zero_returns_weekend_unchanged():
    assert add_business_days(date(2024, 1, 6), 0) == date(2024, 1, 6)


def test_negative_counts_weekdays_excluding_start():
    assert add_business_days(date(2024, 1, 10), -2) == date(2024, 1, 8)


def test_negative_skips_weekend_before_monday():
    assert add_business_days(date(2024, 1, 8), -1) == date(2024, 1, 5)


def test_negative_from_weekend_counts_friday_as_first():
    assert add_business_days(date(2024, 1, 7), -1) == date(2024, 1, 5)


def test_leap_day_is_counted_when_weekday():
    assert add_business_days(date(2024, 2, 28), 1) == date(2024, 2, 29)


def test_weekday_new_year_day_counts_as_business_day():
    assert add_business_days(date(2023, 12, 29), 1) == date(2024, 1, 1)


def test_rejects_non_date_start():
    with pytest.raises(TypeError):
        add_business_days("2024-01-01", 1)


def test_rejects_datetime_start():
    with pytest.raises(TypeError):
        add_business_days(datetime(2024, 1, 1, 12, 0), 1)


def test_rejects_non_integer_days():
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 1), 1.5)


def test_rejects_bool_days():
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 1), True)
