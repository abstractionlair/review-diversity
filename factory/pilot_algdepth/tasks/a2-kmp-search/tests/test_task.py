import time

import pytest

from solution import find_all_occurrences


def test_empty_pattern_raises_value_error():
    with pytest.raises(ValueError):
        find_all_occurrences("abc", "")


def test_non_string_text_raises_type_error():
    with pytest.raises(TypeError):
        find_all_occurrences(["a", "b", "c"], "a")


def test_non_string_pattern_raises_type_error():
    with pytest.raises(TypeError):
        find_all_occurrences("abc", None)


def test_empty_text_with_nonempty_pattern_returns_empty_list():
    assert find_all_occurrences("", "a") == []


def test_pattern_longer_than_text_returns_empty_list():
    assert find_all_occurrences("abc", "abcd") == []


def test_pattern_equal_to_text_returns_zero():
    assert find_all_occurrences("needle", "needle") == [0]


def test_pattern_not_present_returns_empty_list():
    assert find_all_occurrences("the quick brown fox", "cat") == []


def test_overlapping_repeated_character_matches_are_included():
    assert find_all_occurrences("aaaa", "aa") == [0, 1, 2]


def test_overlapping_nontrivial_matches_are_included():
    assert find_all_occurrences("banana", "ana") == [1, 3]


def test_single_character_pattern_finds_all_positions():
    assert find_all_occurrences("mississippi", "s") == [2, 3, 5, 6]


def test_prefix_fallback_case():
    assert find_all_occurrences("ababababca", "abababca") == [2]


def test_unicode_text_uses_python_string_indices():
    assert find_all_occurrences("🙂a🙂a🙂", "🙂a") == [0, 2]


def test_adversarial_repeated_prefix_case_runs_quickly():
    text = "a" * 20000 + "b"
    pattern = "a" * 10000 + "b"

    start = time.perf_counter()
    result = find_all_occurrences(text, pattern)
    elapsed = time.perf_counter() - start

    assert result == [10000]
    assert elapsed < 1.5, f"expected O(n + m)-style performance, took {elapsed:.3f}s"
