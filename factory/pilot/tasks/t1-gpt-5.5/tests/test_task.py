from datetime import date, datetime

import pytest

from solution import business_day_offset


def test_zero_offset_on_business_day_returns_start():
    assert business_day_offset(date(2024, 1, 3), 0) == date(2024, 1, 3)


def test_zero_offset_rolls_forward_over_weekend_and_holiday():
    holidays = {date(2024, 1, 8)}
    assert business_day_offset(date(2024, 1, 6), 0, holidays) == date(2024, 1, 9)


def test_positive_offset_skips_weekend():
    assert business_day_offset(date(2024, 1, 5), 1) == date(2024, 1, 8)


def test_positive_offset_skips_holiday():
    holidays = {date(2024, 7, 4)}
    assert business_day_offset(date(2024, 7, 3), 1, holidays) == date(2024, 7, 5)


def test_positive_offset_counts_multiple_business_days():
    assert business_day_offset(date(2024, 1, 4), 3) == date(2024, 1, 9)


def test_negative_offset_skips_weekend():
    assert business_day_offset(date(2024, 1, 8), -1) == date(2024, 1, 5)


def test_negative_offset_skips_holiday():
    holidays = {date(2024, 7, 4)}
    assert business_day_offset(date(2024, 7, 5), -1, holidays) == date(2024, 7, 3)


def test_positive_offset_from_weekend_starts_after_start():
    assert business_day_offset(date(2024, 1, 6), 1) == date(2024, 1, 8)


def test_negative_offset_from_weekend_starts_before_start():
    assert business_day_offset(date(2024, 1, 7), -1) == date(2024, 1, 5)


def test_duplicate_holidays_have_no_additional_effect():
    holidays = [date(2024, 1, 8), date(2024, 1, 8)]
    assert business_day_offset(date(2024, 1, 5), 1, holidays) == date(2024, 1, 9)


def test_invalid_start_values_raise_type_error():
    invalid_starts = ["2024-01-05", datetime(2024, 1, 5, 12, 30)]
    for invalid_start in invalid_starts:
        with pytest.raises(TypeError):
            business_day_offset(invalid_start, 1)


def test_invalid_offset_values_raise_type_error():
    invalid_offsets = [1.5, "1", True]
    for invalid_offset in invalid_offsets:
        with pytest.raises(TypeError):
            business_day_offset(date(2024, 1, 5), invalid_offset)


def test_non_iterable_holidays_raise_type_error():
    with pytest.raises(TypeError):
        business_day_offset(date(2024, 1, 5), 1, object())


def test_invalid_holiday_items_raise_type_error():
    invalid_holiday_sets = [
        ["2024-01-08"],
        [datetime(2024, 1, 8, 9, 0)],
    ]
    for invalid_holidays in invalid_holiday_sets:
        with pytest.raises(TypeError):
            business_day_offset(date(2024, 1, 5), 1, invalid_holidays)
