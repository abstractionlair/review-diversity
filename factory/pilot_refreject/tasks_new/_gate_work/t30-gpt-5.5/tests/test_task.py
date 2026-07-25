import pytest
from datetime import date

from solution import add_business_days


def test_zero_days_returns_start_unchanged_even_when_non_business():
    start = date(2024, 6, 8)  # Saturday
    holidays = [start]

    assert add_business_days(start, 0, holidays) == start


def test_positive_one_day_skips_weekend():
    assert add_business_days(date(2024, 6, 7), 1) == date(2024, 6, 10)


def test_positive_multiple_days_across_weekend():
    assert add_business_days(date(2024, 6, 6), 3) == date(2024, 6, 11)


def test_holiday_is_skipped_when_moving_forward():
    holidays = [date(2024, 12, 25)]

    assert add_business_days(date(2024, 12, 24), 1, holidays) == date(2024, 12, 26)


def test_negative_one_day_skips_weekend():
    assert add_business_days(date(2024, 6, 10), -1) == date(2024, 6, 7)


def test_holiday_is_skipped_when_moving_backward():
    holidays = [date(2024, 12, 25)]

    assert add_business_days(date(2024, 12, 26), -1, holidays) == date(2024, 12, 24)


def test_starting_holiday_is_not_counted_or_adjusted_before_counting():
    holidays = [date(2024, 12, 25)]

    assert add_business_days(date(2024, 12, 25), 1, holidays) == date(2024, 12, 26)


def test_starting_weekend_is_not_adjusted_before_counting():
    assert add_business_days(date(2024, 6, 8), 1) == date(2024, 6, 10)


def test_weekend_holiday_has_no_extra_effect():
    holidays = [date(2024, 6, 9)]  # Sunday

    assert add_business_days(date(2024, 6, 7), 1, holidays) == date(2024, 6, 10)


def test_empty_holidays_iterable_is_allowed():
    assert add_business_days(date(2024, 1, 2), 2, []) == date(2024, 1, 4)


def test_invalid_start_type_raises_type_error():
    with pytest.raises(TypeError):
        add_business_days("2024-01-01", 1)


@pytest.mark.parametrize("bad_days", [1.5, "2", True, False])
def test_invalid_days_type_raises_type_error(bad_days):
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 1), bad_days)


def test_non_iterable_holidays_raises_type_error():
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 1), 1, None)


def test_invalid_holiday_item_type_raises_type_error():
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 1), 1, [date(2024, 1, 2), "2024-01-03"])
