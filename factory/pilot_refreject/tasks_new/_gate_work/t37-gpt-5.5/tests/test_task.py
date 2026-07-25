import pytest

from solution import expand_cron_field


def test_wildcard_returns_entire_inclusive_range():
    assert expand_cron_field("*", 2, 5) == [2, 3, 4, 5]


def test_values_are_sorted_and_deduplicated():
    assert expand_cron_field("5,1,3,3", 0, 10) == [1, 3, 5]


def test_ranges_are_inclusive():
    assert expand_cron_field("4-7", 0, 10) == [4, 5, 6, 7]


def test_wildcard_step_starts_at_min_value():
    assert expand_cron_field("*/20", 0, 59) == [0, 20, 40]


def test_range_step_includes_aligned_end_value():
    assert expand_cron_field("10-20/5", 0, 59) == [10, 15, 20]


def test_mixed_items_are_union_of_all_selected_values():
    assert expand_cron_field("1-3,10,*/20", 0, 59) == [0, 1, 2, 3, 10, 20, 40]


def test_symbolic_names_are_case_insensitive_and_work_in_ranges_with_steps():
    names = {
        "sun": 0,
        "mon": 1,
        "tue": 2,
        "wed": 3,
        "thu": 4,
        "fri": 5,
        "sat": 6,
    }
    assert expand_cron_field("Mon-FRI/2,Sun", 0, 6, names) == [0, 1, 3, 5]


def test_whitespace_around_items_and_separators_is_ignored():
    assert expand_cron_field(" 1 , 3 - 4 / 1 ", 0, 10) == [1, 3, 4]


@pytest.mark.parametrize(
    "field",
    [
        "",
        "   ",
        "1,,2",
        ",1",
        "1,",
        "1-",
        "-3",
        "1/2/3",
        "*/x",
    ],
)
def test_malformed_field_raises_value_error(field):
    with pytest.raises(ValueError):
        expand_cron_field(field, 0, 10)


@pytest.mark.parametrize(
    "args, kwargs",
    [
        ((123, 0, 5), {}),
        (("*", "0", 5), {}),
        (("*", 0, False), {}),
        (("*", 0, 5), {"names": [("mon", 1)]}),
        (("mon", 0, 6), {"names": {1: 1}}),
        (("mon", 0, 6), {"names": {"mon": "1"}}),
    ],
)
def test_invalid_argument_types_raise_type_error(args, kwargs):
    with pytest.raises(TypeError):
        expand_cron_field(*args, **kwargs)


@pytest.mark.parametrize(
    "field,min_value,max_value,names",
    [
        ("*", 5, 0, None),
        ("mon", 0, 6, {"mon": 7}),
    ],
)
def test_invalid_bounds_or_name_values_raise_value_error(field, min_value, max_value, names):
    with pytest.raises(ValueError):
        expand_cron_field(field, min_value, max_value, names)


@pytest.mark.parametrize(
    "field,min_value,max_value,names",
    [
        ("60", 0, 59, None),
        ("5-1", 0, 10, None),
        ("*/0", 0, 10, None),
        ("*/-1", 0, 10, None),
        ("mon", 0, 6, {"tue": 2}),
    ],
)
def test_invalid_selections_raise_value_error(field, min_value, max_value, names):
    with pytest.raises(ValueError):
        expand_cron_field(field, min_value, max_value, names)
