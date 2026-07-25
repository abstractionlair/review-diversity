import pytest
from solution import rle_encode, rle_decode


def test_encode_empty_string():
    assert rle_encode("") == ""


def test_decode_empty_string():
    assert rle_decode("") == ""


def test_encode_single_character():
    assert rle_encode("A") == "A"


def test_decode_single_character():
    assert rle_decode("A") == "A"


def test_encode_run_of_one_has_no_prefix():
    # Each character appears once — no numeric prefix allowed
    assert rle_encode("ABC") == "ABC"


def test_encode_basic_runs():
    assert rle_encode("AAABBC") == "3A2BC"


def test_encode_all_same():
    assert rle_encode("AAAA") == "4A"


def test_encode_mixed_runs():
    # "AABBA" -> two A's, two B's, one A
    assert rle_encode("AABBA") == "2A2BA"


def test_encode_multi_digit_count():
    # 12 A's should produce "12A"
    assert rle_encode("A" * 12) == "12A"


def test_encode_digits_as_characters():
    # Three '1' characters -> "31"
    assert rle_encode("111") == "31"
    # Two '2's then two '3's -> "2223"
    assert rle_encode("2233") == "2223"


def test_decode_basic():
    assert rle_decode("3A2BC") == "AAABBC"


def test_decode_multi_digit_count():
    # "12A" means twelve A's
    assert rle_decode("12A") == "A" * 12


def test_decode_no_prefix_means_one():
    assert rle_decode("ABC") == "ABC"


def test_roundtrip_non_digit_string():
    original = "AABBAACCCDDDDEEEEEFFFFFF"
    assert rle_decode(rle_encode(original)) == original


def test_encode_case_sensitive():
    # 'a' and 'A' are different characters — two runs of length 1
    assert rle_encode("aA") == "aA"
    assert rle_encode("aaAA") == "2a2A"
