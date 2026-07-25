import pytest
from solution import rle_encode, rle_decode


def test_encode_empty_string():
    assert rle_encode("") == ""


def test_decode_empty_string():
    assert rle_decode("") == ""


def test_encode_single_character():
    assert rle_encode("a") == "1a"


def test_decode_single_run_of_one():
    assert rle_decode("1a") == "a"


def test_encode_all_same_characters():
    assert rle_encode("aaaa") == "4a"


def test_encode_all_distinct_characters():
    assert rle_encode("abcd") == "1a1b1c1d"


def test_encode_mixed_runs():
    assert rle_encode("aaabbc") == "3a2b1c"


def test_decode_multi_digit_count():
    assert rle_decode("10z") == "z" * 10


def test_roundtrip():
    test_cases = [
        "hello",
        "aaabbbccc",
        "aabbccdd",
        "abcdefg",
        "zzzzz",
        "a b c",
        "112233",
    ]
    for s in test_cases:
        assert rle_decode(rle_encode(s)) == s, f"Roundtrip failed for: {s!r}"


def test_decode_raises_valueerror_on_malformed_no_leading_digit():
    with pytest.raises(ValueError):
        rle_decode("abc")


def test_decode_raises_valueerror_trailing_digits():
    with pytest.raises(ValueError):
        rle_decode("3a2")


def test_encode_digit_characters():
    # "111" is three '1' characters, encodes to "31"
    assert rle_encode("111") == "31"


def test_decode_digit_characters():
    # "31" means three '1' characters
    assert rle_decode("31") == "111"


def test_encode_string_with_spaces():
    assert rle_encode("a  b") == "1a2 1b"


def test_decode_string_with_spaces():
    assert rle_decode("1a2 1b") == "a  b"
