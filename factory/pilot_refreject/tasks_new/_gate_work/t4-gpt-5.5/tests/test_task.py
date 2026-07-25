import pytest

from solution import longest_balanced_span


def test_empty_input_returns_none():
    assert longest_balanced_span([]) is None


def test_no_balanced_span_returns_none():
    assert longest_balanced_span(["A", "A", "A"]) is None


def test_minimal_balanced_pair_returns_half_open_range():
    assert longest_balanced_span(["B", "A"]) == (0, 2)


def test_entire_balanced_list_returns_full_range():
    assert longest_balanced_span(["A", "B", "B", "A"]) == (0, 4)


def test_longest_span_may_start_at_zero_with_imbalanced_tail():
    assert longest_balanced_span(["A", "A", "B", "B", "B"]) == (0, 4)


def test_longest_span_may_end_at_len_with_imbalanced_head():
    assert longest_balanced_span(["A", "A", "A", "B", "B"]) == (1, 5)


def test_tie_for_maximum_length_uses_smallest_start_index():
    assert longest_balanced_span(["A", "B", "A", "A", "A", "B"]) == (0, 2)


def test_longest_span_uses_earliest_matching_balance():
    assert longest_balanced_span(["A", "B", "A", "B", "B"]) == (0, 4)


def test_invalid_event_value_raises_value_error():
    with pytest.raises(ValueError):
        longest_balanced_span(["A", "C", "B"])


def test_event_validation_is_case_sensitive():
    with pytest.raises(ValueError):
        longest_balanced_span(["A", "a", "B"])


def test_input_list_is_not_modified():
    events = ["A", "B", "A", "B", "B"]
    original = events.copy()

    longest_balanced_span(events)

    assert events == original
