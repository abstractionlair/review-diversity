import pytest

from solution import add_months


def test_preserves_day_when_target_month_has_day():
    assert add_months("2023-05-10", 2) == "2023-07-10"


def test_clamps_to_last_day_of_shorter_non_leap_february():
    assert add_months("2023-01-31", 1) == "2023-02-28"


def test_clamps_to_last_day_of_leap_february():
    assert add_months("2024-01-31", 1) == "2024-02-29"


def test_addition_is_direct_not_iterative():
    assert add_months("2023-01-31", 2) == "2023-03-31"


def test_supports_negative_months_with_clamping():
    assert add_months("2023-03-31", -1) == "2023-02-28"


def test_crosses_year_boundary_forward():
    assert add_months("2023-12-15", 2) == "2024-02-15"


def test_zero_months_returns_same_valid_date():
    assert add_months("0001-01-01", 0) == "0001-01-01"


def test_rejects_non_zero_padded_format():
    with pytest.raises(ValueError):
        add_months("2023-1-05", 1)


def test_rejects_invalid_calendar_date():
    with pytest.raises(ValueError):
        add_months("2023-02-29", 1)


def test_rejects_non_string_date():
    with pytest.raises(TypeError):
        add_months(20230101, 1)


def test_rejects_bool_months():
    with pytest.raises(TypeError):
        add_months("2023-01-01", True)


def test_rejects_non_integer_months():
    with pytest.raises(TypeError):
        add_months("2023-01-01", 1.5)


def test_rejects_result_before_year_one():
    with pytest.raises(ValueError):
        add_months("0001-01-31", -1)


def test_rejects_result_after_year_9999():
    with pytest.raises(ValueError):
        add_months("9999-12-01", 1)
