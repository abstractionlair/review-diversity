from datetime import date, datetime

import pytest

from solution import add_business_days


def test_zero_days_on_business_day_returns_start():
    assert add_business_days(date(2024, 6, 5), 0) == date(2024, 6, 5)


def test_zero_days_on_weekend_moves_to_next_monday():
    assert add_business_days(date(2024, 6, 8), 0) == date(2024, 6, 10)


def test_zero_days_on_holiday_moves_to_next_business_day():
    assert add_business_days(
        date(2024, 7, 4),
        0,
        holidays={date(2024, 7, 4)},
    ) == date(2024, 7, 5)


def test_positive_days_skip_weekends():
    assert add_business_days(date(2024, 6, 7), 1) == date(2024, 6, 10)


def test_negative_days_skip_weekends():
    assert add_business_days(date(2024, 6, 10), -1) == date(2024, 6, 7)


def test_positive_days_skip_consecutive_holidays_and_weekend():
    assert add_business_days(
        date(2024, 5, 22),
        2,
        holidays={date(2024, 5, 23), date(2024, 5, 24)},
    ) == date(2024, 5, 28)


def test_negative_days_skip_holidays():
    assert add_business_days(
        date(2024, 1, 3),
        -1,
        holidays={date(2024, 1, 2)},
    ) == date(2024, 1, 1)


def test_start_date_is_not_counted_for_positive_days():
    assert add_business_days(date(2024, 6, 3), 1) == date(2024, 6, 4)


def test_start_date_is_not_counted_even_if_holiday():
    assert add_business_days(
        date(2024, 7, 4),
        1,
        holidays={date(2024, 7, 4)},
    ) == date(2024, 7, 5)


def test_generator_holidays_duplicates_and_weekend_holidays():
    holidays = (
        d
        for d in [
            date(2024, 1, 1),
            date(2024, 1, 1),
            date(2023, 12, 31),
        ]
    )
    assert add_business_days(date(2023, 12, 29), 1, holidays) == date(2024, 1, 2)


def test_crosses_year_boundary_with_holiday():
    assert add_business_days(
        date(2024, 12, 30),
        3,
        holidays={date(2025, 1, 1)},
    ) == date(2025, 1, 3)


@pytest.mark.parametrize(
    "bad_start",
    [
        "2024-06-05",
        datetime(2024, 6, 5, 12, 0),
    ],
)
def test_rejects_invalid_start_values(bad_start):
    with pytest.raises(TypeError):
        add_business_days(bad_start, 1)


def test_rejects_bool_days():
    with pytest.raises(TypeError):
        add_business_days(date(2024, 6, 5), True)


def test_rejects_non_integer_days():
    with pytest.raises(TypeError):
        add_business_days(date(2024, 6, 5), 1.5)


@pytest.mark.parametrize(
    "bad_holidays",
    [
        None,
        ["2024-01-01"],
        [datetime(2024, 1, 1, 0, 0)],
    ],
)
def test_rejects_invalid_holidays(bad_holidays):
    with pytest.raises(TypeError):
        add_business_days(date(2024, 1, 2), 1, bad_holidays)
