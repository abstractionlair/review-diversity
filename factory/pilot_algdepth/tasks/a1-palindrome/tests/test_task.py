import time

import pytest

from solution import longest_palindromic_substring


def test_empty_string_returns_empty_string():
    assert longest_palindromic_substring("") == ""


def test_single_character_returns_itself():
    assert longest_palindromic_substring("x") == "x"


def test_all_identical_characters_returns_whole_string():
    assert longest_palindromic_substring("aaaaaaaa") == "aaaaaaaa"


def test_no_palindrome_longer_than_one_uses_leftmost_character():
    assert longest_palindromic_substring("abcdefg") == "a"


def test_even_length_palindrome_embedded_in_noise():
    assert longest_palindromic_substring("zzabbay") == "abba"


def test_odd_length_palindrome_embedded_in_noise():
    assert longest_palindromic_substring("xxracecaryy") == "racecar"


def test_tie_between_overlapping_odd_palindromes_uses_leftmost():
    assert longest_palindromic_substring("babad") == "bab"


def test_tie_between_separate_maximum_palindromes_uses_leftmost():
    assert longest_palindromic_substring("xyzyxabcba") == "xyzyx"


def test_case_sensitive_comparison():
    assert longest_palindromic_substring("Aa") == "A"


def test_unicode_characters_are_handled_as_characters():
    assert longest_palindromic_substring("ab😊ba") == "ab😊ba"


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        longest_palindromic_substring(["a", "a"])


def test_long_identical_string_performance():
    s = "a" * 15000

    start = time.perf_counter()
    result = longest_palindromic_substring(s)
    elapsed = time.perf_counter() - start

    assert result == s
    assert elapsed < 1.5
