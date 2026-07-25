import pytest

from solution import parse_query


def test_empty_query_returns_empty_dict():
    assert parse_query("") == {}
    assert parse_query("?") == {}


def test_non_string_query_raises_type_error():
    with pytest.raises(TypeError):
        parse_query(None)


def test_basic_key_value_pairs_are_parsed():
    assert parse_query("a=1&b=two") == {"a": ["1"], "b": ["two"]}


def test_single_leading_question_mark_is_ignored():
    assert parse_query("?a=1&b=2") == {"a": ["1"], "b": ["2"]}


def test_only_one_leading_question_mark_is_ignored():
    assert parse_query("??a=1") == {"?a": ["1"]}


def test_empty_segments_are_ignored():
    assert parse_query("&&a=1&&b=2&") == {"a": ["1"], "b": ["2"]}


def test_missing_equals_means_empty_value():
    assert parse_query("flag&a=1") == {"flag": [""], "a": ["1"]}


def test_split_on_first_equals_only_and_allow_empty_key():
    assert parse_query("token=a=b=c&=empty-key") == {
        "token": ["a=b=c"],
        "": ["empty-key"],
    }


def test_duplicate_keys_preserve_value_order():
    assert parse_query("tag=red&tag=blue&tag=green") == {
        "tag": ["red", "blue", "green"]
    }


def test_plus_and_percent_decoding_utf8():
    assert parse_query("q=hello+world&sym=%E2%9C%93") == {
        "q": ["hello world"],
        "sym": ["✓"],
    }


def test_percent_encoded_plus_remains_literal_plus():
    assert parse_query("x=a%2Bb+c") == {"x": ["a+b c"]}


def test_invalid_percent_escape_raises_value_error():
    with pytest.raises(ValueError):
        parse_query("bad=%G1")


def test_invalid_utf8_percent_bytes_raise_value_error():
    with pytest.raises(ValueError):
        parse_query("bad=%FF")
