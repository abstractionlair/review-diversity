import pytest
from solution import rle_encode, rle_decode


# --- rle_encode tests ---

def test_encode_empty_string():
    assert rle_encode("") == ""


def test_encode_single_character():
    assert rle_encode("a") == "a"


def test_encode_run_of_one_no_count():
    # Each character in "abcd" is a run of 1, so no numeric prefix
    assert rle_encode("abcd") == "abcd"


def test_encode_run_length_greater_than_one():
    assert rle_encode("aabbbcccc") == "2a3b4c"


def test_encode_all_same_characters():
    assert rle_encode("aaaa") == "4a"


def test_encode_mixed_runs():
    # "aaab" has a run of 3 'a' and a run of 1 'b'
    assert rle_encode("aaab") == "3ab"


def test_encode_digit_characters_treated_as_ordinary():
    # "111" is three '1' characters — a run of 3 ones
    assert rle_encode("111") == "31"


def test_encode_raises_type_error_for_non_string():
    with pytest.raises(TypeError):
        rle_encode(123)
    with pytest.raises(TypeError):
        rle_encode(None)
    with pytest.raises(TypeError):
        rle_encode(["a", "a"])


# --- rle_decode tests ---

def test_decode_empty_string():
    assert rle_decode("") == ""


def test_decode_no_counts():
    # No numeric prefixes means each character has count 1
    assert rle_decode("abcd") == "abcd"


def test_decode_with_counts():
    assert rle_decode("2a3b4c") == "aabbbcccc"


def test_decode_single_character_no_count():
    assert rle_decode("a") == "a"


def test_decode_multi_digit_count():
    # "10a" should decode to 10 'a' characters
    assert rle_decode("10a") == "a" * 10


def test_decode_all_same():
    assert rle_decode("4a") == "aaaa"


def test_decode_mixed_with_run_of_one():
    # "3ab" → "aaab" (run of 3 'a', then run of 1 'b')
    assert rle_decode("3ab") == "aaab"


def test_decode_raises_type_error_for_non_string():
    with pytest.raises(TypeError):
        rle_decode(42)
    with pytest.raises(TypeError):
        rle_decode(None)


# --- round-trip tests ---

def test_round_trip_letters_only():
    original = "aabbbccddddeeee"
    assert rle_decode(rle_encode(original)) == original


def test_round_trip_no_repeats():
    original = "abcdefgh"
    assert rle_decode(rle_encode(original)) == original


def test_round_trip_single_char():
    original = "z"
    assert rle_decode(rle_encode(original)) == original


def test_round_trip_long_run():
    original = "a" * 25 + "b" * 3 + "c"
    assert rle_decode(rle_encode(original)) == original
