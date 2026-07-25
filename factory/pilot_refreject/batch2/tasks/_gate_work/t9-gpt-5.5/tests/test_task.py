import datetime as dt

import pytest

from solution import add_business_days


def test_zero_offset_returns_start_even_if_weekend_and_holiday():
    start = dt.date(2024, 6, 1)  # Saturday
    assert add_business_days(start, 0, {start}) == start


def test_empty_holiday_set_behaves_like_no_holidays():
    assert add_business_days(dt.date(2024, 4, 10), 2, set()) == dt.date(2024, 4, 12)


def test_positive_offset_skips_weekend():
    assert add_business_days(dt.date(2024, 5, 3), 1) == dt.date(2024, 5, 6)


def test_negative_offset_skips_weekend():
    assert add_business_days(dt.date(2024, 5, 6), -1) == dt.date(2024, 5, 3)


def test_positive_offset_from_weekend_counts_after_start():
    assert add_business_days(dt.date(2024, 5, 4), 1) == dt.date(2024, 5, 6)


def test_negative_offset_from_weekend_counts_before_start():
    assert add_business_days(dt.date(2024, 5, 5), -1) == dt.date(2024, 5, 3)


def test_positive_offset_skips_weekday_holiday():
    holidays = {dt.date(2024, 7, 4)}
    assert add_business_days(dt.date(2024, 7, 3), 1, holidays) == dt.date(2024, 7, 5)


def test_negative_offset_skips_weekday_holiday():
    holidays = {dt.date(2024, 1, 1)}
    assert add_business_days(dt.date(2024, 1, 2), -1, holidays) == dt.date(2023, 12, 29)


def test_holiday_on_weekend_has_no_extra_effect():
    holidays = {dt.date(2024, 7, 6), dt.date(2024, 7, 7)}
    assert add_business_days(dt.date(2024, 7, 5), 1, holidays) == dt.date(2024, 7, 8)


def test_multiple_holidays_and_weekend_are_all_skipped():
    holidays = {dt.date(2024, 12, 25), dt.date(2024, 12, 26)}
    assert add_business_days(dt.date(2024, 12, 23), 4, holidays) == dt.date(2024, 12, 31)


def test_start_date_must_be_date():
    with pytest.raises(TypeError):
        add_business_days("2024-01-01", 1)


def test_datetime_start_date_is_rejected():
    with pytest.raises(TypeError):
        add_business_days(dt.datetime(2024, 1, 1, 12, 0), 1)


@pytest.mark.parametrize("bad_offset", [1.5, "1", True])
def test_offset_must_be_int_not_bool(bad_offset):
    with pytest.raises(TypeError):
        add_business_days(dt.date(2024, 1, 1), bad_offset)


def test_holidays_must_be_set_or_none():
    with pytest.raises(TypeError):
        add_business_days(dt.date(2024, 1, 1), 1, [dt.date(2024, 1, 2)])


@pytest.mark.parametrize("bad_holiday", ["2024-01-01", dt.datetime(2024, 1, 1, 0, 0)])
def test_holiday_members_must_be_dates_not_datetimes(bad_holiday):
    with pytest.raises(TypeError):
        add_business_days(dt.date(2024, 1, 1), 1, {bad_holiday})
