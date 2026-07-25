import datetime as dt

import pytest

from solution import add_business_days


def test_counts_forward_weekdays_excluding_start():
    assert add_business_days(dt.date(2025, 1, 6), 3) == dt.date(2025, 1, 9)


def test_forward_skips_weekend_after_friday():
    assert add_business_days(dt.date(2025, 1, 3), 1) == dt.date(2025, 1, 6)


def test_forward_crosses_month_boundary():
    assert add_business_days(dt.date(2025, 1, 31), 1) == dt.date(2025, 2, 3)


def test_forward_skips_holiday_dates():
    holidays = {dt.date(2024, 12, 25)}
    assert add_business_days(dt.date(2024, 12, 23), 3, holidays) == dt.date(2024, 12, 27)


def test_forward_skips_consecutive_holidays_and_weekend():
    holidays = {dt.date(2024, 12, 25), dt.date(2024, 12, 26)}
    assert add_business_days(dt.date(2024, 12, 24), 2, holidays) == dt.date(2024, 12, 30)


def test_counts_backward_skipping_weekend():
    assert add_business_days(dt.date(2025, 1, 6), -1) == dt.date(2025, 1, 3)


def test_counts_backward_skipping_holiday():
    holidays = {dt.date(2025, 1, 6)}
    assert add_business_days(dt.date(2025, 1, 7), -1, holidays) == dt.date(2025, 1, 3)


def test_zero_days_returns_start_even_when_non_business():
    start = dt.date(2025, 1, 4)
    holidays = {start}
    assert add_business_days(start, 0, holidays) == start


def test_start_on_weekend_is_not_counted():
    assert add_business_days(dt.date(2025, 1, 4), 1) == dt.date(2025, 1, 6)


def test_start_on_holiday_is_not_counted():
    holidays = {dt.date(2025, 1, 6)}
    assert add_business_days(dt.date(2025, 1, 6), 1, holidays) == dt.date(2025, 1, 7)


def test_weekend_holidays_do_not_change_result():
    holidays = {dt.date(2025, 1, 4)}
    assert add_business_days(dt.date(2025, 1, 3), 1, holidays) == dt.date(2025, 1, 6)


@pytest.mark.parametrize(
    "bad_start",
    [
        "2025-01-01",
        dt.datetime(2025, 1, 1, 12, 0),
    ],
)
def test_rejects_invalid_start_date_values(bad_start):
    with pytest.raises(TypeError):
        add_business_days(bad_start, 1)


@pytest.mark.parametrize("bad_days", [True, 1.5, "2"])
def test_rejects_invalid_days_values(bad_days):
    with pytest.raises(TypeError):
        add_business_days(dt.date(2025, 1, 1), bad_days)


@pytest.mark.parametrize(
    "bad_holidays",
    [
        object(),
        ["2025-01-01"],
        [dt.datetime(2025, 1, 1, 12, 0)],
    ],
)
def test_rejects_invalid_holidays_argument(bad_holidays):
    with pytest.raises(TypeError):
        add_business_days(dt.date(2025, 1, 1), 1, bad_holidays)
