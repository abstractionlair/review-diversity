import pytest

from solution import earliest_common_slot


def test_no_participants_treats_whole_day_as_free():
    assert earliest_common_slot([], 1440) == (0, 1440)


def test_participant_with_no_slots_has_no_common_slot():
    assert earliest_common_slot([[(0, 100)], []], 30) is None


def test_single_calendar_returns_earliest_slot_of_requested_length():
    assert earliest_common_slot([[(50, 120), (200, 300)]], 40) == (50, 90)


def test_unsorted_overlapping_intervals_are_merged():
    calendars = [[(100, 180), (20, 90), (80, 130)]]
    assert earliest_common_slot(calendars, 100) == (20, 120)


def test_touching_intervals_within_one_calendar_are_continuous():
    calendars = [[(10, 20), (20, 30), (30, 45)]]
    assert earliest_common_slot(calendars, 35) == (10, 45)


def test_multiple_calendars_return_common_intersection():
    calendars = [
        [(0, 100), (200, 400)],
        [(50, 250)],
        [(60, 90), (210, 260)],
    ]
    assert earliest_common_slot(calendars, 30) == (60, 90)


def test_exact_fit_at_end_of_day_is_valid():
    assert earliest_common_slot([[(1400, 1440)]], 40) == (1400, 1440)


def test_adjacent_intervals_from_different_participants_do_not_overlap():
    calendars = [
        [(0, 60)],
        [(60, 120)],
    ]
    assert earliest_common_slot(calendars, 1) is None


def test_returns_earliest_when_multiple_common_slots_exist():
    calendars = [
        [(300, 400), (100, 200)],
        [(150, 180), (320, 380)],
    ]
    assert earliest_common_slot(calendars, 20) == (150, 170)


def test_common_interval_shorter_than_duration_returns_none():
    calendars = [
        [(0, 100)],
        [(40, 70)],
    ]
    assert earliest_common_slot(calendars, 31) is None


@pytest.mark.parametrize("duration", [0, -1, 1441, 30.5, "30"])
def test_invalid_duration_raises_value_error(duration):
    with pytest.raises(ValueError):
        earliest_common_slot([[(0, 100)]], duration)


@pytest.mark.parametrize(
    "calendars",
    [
        [[(0, 0)]],
        [[(-1, 10)]],
        [[(10, 1441)]],
        [[(20, 10)]],
        [[("0", 10)]],
        [[(0, 10, 20)]],
    ],
)
def test_invalid_intervals_raise_value_error(calendars):
    with pytest.raises(ValueError):
        earliest_common_slot(calendars, 5)


def test_input_calendars_are_not_mutated():
    calendars = [
        [(100, 200), (0, 50)],
        [(20, 120)],
    ]
    original = [list(calendar) for calendar in calendars]

    earliest_common_slot(calendars, 30)

    assert calendars == original
