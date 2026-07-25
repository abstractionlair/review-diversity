from datetime import date, datetime

import pytest

from solution import business_day_offset


def test_zero_offset_returns_start_date_unchanged_even_if_non_business_day():
    start = date(2024, 1, 6)  # Saturday
    assert business_day_offset(start, 0, holidays=[start]) == start


def test_positive_offset_skips_weekend():
    assert business_day_offset(date(2024, 5, 3), 1) == date(2024, 5, 6)


def test_negative_offset_skips_weekend():
    assert business_day_offset(date(2024, 5, 6), -1) == date(2024, 5, 3)


def test_positive_offset_skips_weekday_holiday():
    holidays = [date(2024, 7, 4)]
    assert business_day_offset(date(2024, 7, 3), 2, holidays) == date(2024, 7, 8)


def test_negative_offset_skips_weekday_holiday():
    holidays = [date(2024, 7, 5)]
    assert business_day_offset(date(2024, 7, 8), -2, holidays) == date(2024, 7, 3)


def test_weekend_holiday_has_no_extra_effect():
    holidays = [date(2024, 5, 4)]  # Saturday
    assert business_day_offset(date(2024, 5, 3), 1, holidays) == date(2024, 5, 6)


def test_start_date_that_is_weekend_is_not_counted_or_adjusted_first():
    assert business_day_offset(date(2024, 1, 13), 1) == date(2024, 1, 15)


def test_holidays_may_be_any_iterable_and_duplicates_do_not_matter():
    holidays = (d for d in [date(2024, 1, 2), date(2024, 1, 2)])
    assert business_day_offset(date(2024, 1, 1), 1, holidays) == date(2024, 1, 3)


def test_start_date_must_be_exact_date_not_datetime():
    with pytest.raises(TypeError):
        business_day_offset(datetime(2024, 1, 1, 12, 0), 1)


def test_offset_must_be_int_and_bool_is_invalid():
    with pytest.raises(TypeError):
        business_day_offset(date(2024, 1, 1), True)


def test_holidays_must_be_iterable():
    with pytest.raises(TypeError):
        business_day_offset(date(2024, 1, 1), 1, holidays=42)


def test_holiday_items_must_be_exact_dates():
    with pytest.raises(TypeError):
        business_day_offset(date(2024, 1, 1), 1, holidays=[datetime(2024, 1, 2, 9, 30)])
