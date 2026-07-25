import datetime as dt

import pytest

from solution import add_business_days


def d(year, month, day):
    return dt.date(year, month, day)


def test_positive_offset_within_same_workweek():
    assert add_business_days(d(2025, 1, 6), 3) == d(2025, 1, 9)


def test_zero_offset_returns_start_date_even_when_non_business_day():
    holiday = d(2025, 7, 5)
    assert add_business_days(holiday, 0, holidays=[holiday]) == holiday


def test_positive_offset_skips_weekend():
    assert add_business_days(d(2025, 1, 3), 1) == d(2025, 1, 6)


def test_positive_offset_from_weekend_starts_counting_after_start_date():
    assert add_business_days(d(2025, 1, 4), 1) == d(2025, 1, 6)


def test_positive_offset_skips_holiday():
    holidays = [d(2025, 12, 24)]
    assert add_business_days(d(2025, 12, 22), 3, holidays=holidays) == d(2025, 12, 26)


def test_positive_offset_handles_year_boundary_and_holiday():
    holidays = [d(2025, 1, 1)]
    assert add_business_days(d(2024, 12, 31), 1, holidays=holidays) == d(2025, 1, 2)


def test_negative_offset_skips_weekend():
    assert add_business_days(d(2025, 1, 6), -1) == d(2025, 1, 3)


def test_negative_offset_skips_holiday():
    holidays = [d(2025, 12, 25)]
    assert add_business_days(d(2025, 12, 26), -2, holidays=holidays) == d(2025, 12, 23)


def test_negative_offset_from_weekend_starts_counting_before_start_date():
    assert add_business_days(d(2025, 1, 5), -1) == d(2025, 1, 3)


@pytest.mark.parametrize("bad_start", ["2025-01-01", dt.datetime(2025, 1, 1)])
def test_rejects_invalid_start_date_type(bad_start):
    with pytest.raises(TypeError):
        add_business_days(bad_start, 1)


@pytest.mark.parametrize("bad_offset", [1.5, "2", True])
def test_rejects_invalid_offset_type(bad_offset):
    with pytest.raises(TypeError):
        add_business_days(d(2025, 1, 1), bad_offset)


def test_rejects_non_iterable_holidays_argument():
    with pytest.raises(TypeError):
        add_business_days(d(2025, 1, 1), 1, holidays=object())


@pytest.mark.parametrize("bad_holiday", ["2025-01-02", dt.datetime(2025, 1, 2)])
def test_rejects_invalid_holiday_element_type(bad_holiday):
    with pytest.raises(TypeError):
        add_business_days(d(2025, 1, 1), 1, holidays=[bad_holiday])
