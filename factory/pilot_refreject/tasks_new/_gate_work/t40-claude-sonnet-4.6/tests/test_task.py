from solution import rle_encode, rle_decode


def test_encode_empty_string():
    assert rle_encode("") == ""


def test_decode_empty_string():
    assert rle_decode("") == ""


def test_encode_single_character():
    assert rle_encode("a") == "1a"


def test_decode_single_character():
    assert rle_decode("1a") == "a"


def test_encode_single_long_run():
    assert rle_encode("aaaa") == "4a"


def test_decode_single_long_run():
    assert rle_decode("4a") == "aaaa"


def test_encode_all_distinct():
    assert rle_encode("abcd") == "1a1b1c1d"


def test_encode_multi_digit_count():
    assert rle_encode("a" * 12) == "12a"


def test_decode_multi_digit_count():
    assert rle_decode("10x2y") == "x" * 10 + "y" * 2


def test_encode_mixed_runs():
    assert rle_encode("aabbbcccc") == "2a3b4c"


def test_decode_mixed_runs():
    assert rle_decode("2a3b4c") == "aabbbcccc"


def test_encode_digit_as_character():
    # "111" is three '1' characters → encoded as "31"
    assert rle_encode("111") == "31"


def test_decode_digit_as_character():
    # "31" means three '1' characters
    assert rle_decode("31") == "111"


def test_decode_count_zero():
    assert rle_decode("0a") == ""


def test_round_trip():
    test_cases = [
        "hello world",
        "aabbccdd",
        "aaabbbccc",
        "   spaces   ",
        "a" * 15 + "b" * 3 + "c",
        "abcdef",
        "zzzzzzzzzzz",  # 11 z's
    ]
    for s in test_cases:
        assert rle_decode(rle_encode(s)) == s, f"Round-trip failed for: {repr(s)}"

