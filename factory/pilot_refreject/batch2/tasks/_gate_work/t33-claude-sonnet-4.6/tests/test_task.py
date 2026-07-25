import pytest
from solution import rle_encode, rle_decode


# --- rle_encode tests ---

def test_encode_empty_string():
    assert rle_encode("") == ""


def test_encode_single_character():
    assert rle_encode("a") == "1a"


def test_encode_all_same_characters():
    assert rle_encode("aaaa") == "4a"


def test_encode_all_different_characters():
    assert rle_encode("abcd") == "1a1b1c1d"


def test_encode_mixed_runs():
    assert rle_encode("aaabbc") == "3a2b1c"


def test_encode_two_groups():
    assert rle_encode("aabb") == "2a2b"


def test_encode_single_run_count_always_written():
    # Even runs of length 1 must have the count "1" prepended
    result = rle_encode("abc")
    assert result == "1a1b1c"


# --- rle_decode tests ---

def test_decode_empty_string():
    assert rle_decode("") == ""


def test_decode_single_token():
    assert rle_decode("1a") == "a"


def test_decode_multi_digit_count():
    assert rle_decode("10a") == "aaaaaaaaaa"


def test_decode_mixed_tokens():
    assert rle_decode("3a2b1c") == "aaabbc"


def test_decode_zero_count():
    # count of zero produces no characters for that token
    assert rle_decode("0a") == ""


def test_encode_decode_roundtrip():
    original = "aaabbbcccdddaaa"
    assert rle_decode(rle_encode(original)) == original


def test_encode_decode_roundtrip_all_unique():
    original = "abcdefg"
    assert rle_decode(rle_encode(original)) == original


def test_decode_invalid_starts_with_non_digit():
    with pytest.raises(ValueError, match="(?i)invalid"):
        rle_decode("a3b")


def test_decode_invalid_trailing_digits_no_char():
    with pytest.raises(ValueError, match="(?i)invalid"):
        rle_decode("3a2")


def test_decode_invalid_only_digits():
    with pytest.raises(ValueError, match="(?i)invalid"):
        rle_decode("123")
