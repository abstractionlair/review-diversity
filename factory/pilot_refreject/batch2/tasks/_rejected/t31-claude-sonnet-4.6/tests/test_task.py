import pytest
from solution import rle_encode, rle_decode


def test_encode_empty_string():
    assert rle_encode("") == ""


def test_decode_empty_string():
    assert rle_decode("") == ""


def test_encode_single_character():
    assert rle_encode("a") == "1a"


def test_encode_all_same_characters():
    assert rle_encode("aaaa") == "4a"


def test_encode_no_consecutive_repeats():
    assert rle_encode("abcd") == "1a1b1c1d"


def test_encode_mixed_runs():
    assert rle_encode("aaabbc") == "3a2b1c"


def test_encode_singleton_runs_write_count_explicitly():
    # Every run of length 1 must include the count '1'
    encoded = rle_encode("abc")
    assert encoded == "1a1b1c"
    # Ensure no run is missing its count
    import re
    parts = re.findall(r'(\d+)(.)', encoded)
    assert all(int(count) >= 1 for count, ch in parts)


def test_decode_multi_digit_count():
    assert rle_decode("10a3b") == "aaaaaaaaaabbb"


def test_decode_single_run():
    assert rle_decode("1a") == "a"


def test_encode_spaces_and_special_characters():
    assert rle_encode("  !") == "2 1!"


def test_encode_digit_characters():
    # The character being encoded may itself be a digit
    assert rle_encode("111") == "31"


def test_decode_digit_characters():
    # Decoding where the character is a digit
    assert rle_decode("31") == "111"


def test_round_trip_encode_then_decode():
    test_cases = ["hello world", "aaabbbccc", "a", "abcde", "  !!??"]
    for s in test_cases:
        assert rle_decode(rle_encode(s)) == s, f"Round-trip failed for {s!r}"


def test_decode_raises_on_trailing_digits():
    # Encoded string ends with digits but no character following them
    with pytest.raises(ValueError):
        rle_decode("3a2")


def test_decode_raises_on_leading_non_digit():
    # Encoded string starts with a non-digit character
    with pytest.raises(ValueError):
        rle_decode("a3b")
