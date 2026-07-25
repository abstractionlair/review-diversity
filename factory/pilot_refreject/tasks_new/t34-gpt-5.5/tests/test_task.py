from datetime import date, datetime

import pytest

from solution import add_business_days


def test_zero_days_returns_start_date_even_on_weekend_holiday():
    start = date(2024, 1, 6)  # Saturday
    assert add_business_days(start, 0, {start}) == start


def test_positive_days_excludes_start_date():
    assert add_business_days(date(2024, 1, 8), 3) == date(2024, 1, 11)


def test_positive_days_skip_weekend():
    assert add_business_days(date(2024, 1, 12), 1) == date(2024, 1, 15)


def test_positive_days_skip_weekday_holiday():
    holidays = {date(2024, 1, 15)}
    assert add_business_days(date(2024, 1, 12), 1, holidays) == date(2024, 1, 16)


def test_starting_on_weekend_counts_from_next_calendar_day():
    assert add_business_days(date(2024, 1, 13), 1) == date(2024, 1, 15)


def test_negative_days_skip_weekend():
    assert add_business_days(date(2024, 1, 15), -1) == date(2024, 1, 12)


def test_negative_days_skip_weekday_holiday():
    holidays = {date(2024, 1, 15)}
    assert add_business_days(date(2024, 1, 16), -1, holidays) == date(2024, 1, 12)


def test_weekend_holidays_do_not_create_observed_holidays():
    holidays = {date(2024, 1, 13), date(2024, 1, 14)}
    assert add_business_days(date(2024, 1, 12), 1, holidays) == date(2024, 1, 15)


def test_crosses_year_boundary_and_skips_new_year_holiday():
    holidays = {date(2024, 1, 1)}
    assert add_business_days(date(2023, 12, 29), 1, holidays) == date(2024, 1, 2)


def test_does_not_mutate_holidays_set():
    holidays = {date(2024, 1, 15)}
    original = set(holidays)
    add_business_days(date(2024, 1, 12), 2, holidays)
    assert holidays == original


def test_rejects_datetime_as_start_date():
    with pytest.raises(TypeError):
        add_business_days(datetime(2024, 1, 8, 9, 30), 1)


@pytest.mark.parametrize("bad_days", [1.5, "2", True])
def test_rejects_invalid_days_values(bad_days):
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 8), bad_days)


def test_rejects_non_set_holidays():
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 8), 1, [date(2024, 1, 9)])


@pytest.mark.parametrize("bad_holiday", ["2024-01-09", datetime(2024, 1, 9, 12, 0)])
def test_rejects_invalid_holiday_members(bad_holiday):
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 8), 1, {bad_holiday})
