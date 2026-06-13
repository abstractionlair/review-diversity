import pytest
from solution import rle_encode, rle_decode


def test_encode_empty_string():
    assert rle_encode("") == ""


def test_decode_empty_string():
    assert rle_decode("") == ""


def test_encode_single_character():
    assert rle_encode("a") == "1a"


def test_decode_single_character():
    assert rle_decode("1a") == "a"


def test_encode_all_same():
    assert rle_encode("aaaa") == "4a"


def test_decode_all_same():
    assert rle_decode("4a") == "aaaa"


def test_encode_all_different():
    assert rle_encode("abcd") == "1a1b1c1d"


def test_decode_all_different():
    assert rle_decode("1a1b1c1d") == "abcd"


def test_encode_mixed_runs():
    assert rle_encode("aaabbc") == "3a2b1c"


def test_decode_mixed_runs():
    assert rle_decode("3a2b1c") == "aaabbc"


def test_decode_multi_digit_count():
    assert rle_decode("12a3b") == "a" * 12 + "b" * 3


def test_encode_produces_multi_digit_count():
    s = "a" * 15 + "b" * 2
    assert rle_encode(s) == "15a2b"


def test_decode_multi_digit_at_start():
    assert rle_decode("10x") == "x" * 10


def test_round_trip():
    original = "aaabbbccddddeeee"
    assert rle_decode(rle_encode(original)) == original


def test_round_trip_all_different():
    original = "abcdefgh"
    assert rle_decode(rle_encode(original)) == original


def test_case_sensitivity_encode():
    assert rle_encode("aAbB") == "1a1A1b1B"


def test_case_sensitivity_decode():
    assert rle_decode("1a1A1b1B") == "aAbB"


def test_encode_with_spaces():
    assert rle_encode("a  b") == "1a2 1b"


def test_decode_with_spaces():
    assert rle_decode("1a2 1b") == "a  b"


def test_decode_zero_count_raises():
    with pytest.raises(ValueError):
        rle_decode("0a")


def test_decode_no_character_after_digits_raises():
    with pytest.raises(ValueError):
        rle_decode("3")


def test_decode_starts_with_non_digit_raises():
    with pytest.raises(ValueError):
        rle_decode("a3")
