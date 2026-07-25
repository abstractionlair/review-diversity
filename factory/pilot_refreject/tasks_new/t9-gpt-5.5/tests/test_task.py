import datetime
import pytest

from solution import add_business_days


def test_zero_days_returns_start_even_on_weekend_or_holiday():
    start = datetime.date(2024, 1, 6)  # Saturday
    holidays = [start]
    assert add_business_days(start, 0, holidays) == start


def test_positive_one_skips_weekend_from_friday():
    assert add_business_days(datetime.date(2024, 1, 5), 1) == datetime.date(2024, 1, 8)


def test_positive_multiple_days_counts_only_business_days():
    assert add_business_days(datetime.date(2024, 1, 3), 3) == datetime.date(2024, 1, 8)


def test_positive_days_skip_holiday():
    start = datetime.date(2024, 1, 8)  # Monday
    holidays = [datetime.date(2024, 1, 9)]  # Tuesday
    assert add_business_days(start, 1, holidays) == datetime.date(2024, 1, 10)


def test_nonzero_days_from_weekend_does_not_count_start():
    start = datetime.date(2024, 1, 6)  # Saturday
    assert add_business_days(start, 1) == datetime.date(2024, 1, 8)


def test_negative_one_skips_weekend_from_monday():
    assert add_business_days(datetime.date(2024, 1, 8), -1) == datetime.date(2024, 1, 5)


def test_negative_days_skip_holiday():
    start = datetime.date(2024, 1, 10)  # Wednesday
    holidays = [datetime.date(2024, 1, 9)]  # Tuesday
    assert add_business_days(start, -1, holidays) == datetime.date(2024, 1, 8)


def test_weekend_holiday_has_no_extra_effect():
    start = datetime.date(2024, 1, 5)  # Friday
    holidays = [datetime.date(2024, 1, 6)]  # Saturday
    assert add_business_days(start, 1, holidays) == datetime.date(2024, 1, 8)


def test_duplicate_holidays_have_no_extra_effect():
    start = datetime.date(2024, 1, 8)  # Monday
    holidays = [datetime.date(2024, 1, 9), datetime.date(2024, 1, 9)]
    assert add_business_days(start, 1, holidays) == datetime.date(2024, 1, 10)


def test_start_datetime_is_rejected():
    with pytest.raises(TypeError):
        add_business_days(datetime.datetime(2024, 1, 8, 12, 0), 1)


def test_bool_days_is_rejected():
    with pytest.raises(TypeError):
        add_business_days(datetime.date(2024, 1, 8), True)


def test_invalid_holiday_item_is_rejected():
    with pytest.raises(TypeError):
        add_business_days(datetime.date(2024, 1, 8), 1, [datetime.datetime(2024, 1, 9, 9, 0)])


def test_non_iterable_holidays_is_rejected():
    with pytest.raises(TypeError):
        add_business_days(datetime.date(2024, 1, 8), 1, 123)
