import pytest

from solution import parse_query


def test_empty_query_returns_empty_dict():
    assert parse_query("") == {}
    assert parse_query("?") == {}


def test_single_leading_question_mark_is_ignored():
    assert parse_query("?a=1&b=2") == {"a": ["1"], "b": ["2"]}


def test_empty_segments_are_ignored():
    assert parse_query("&a=1&&b=2&") == {"a": ["1"], "b": ["2"]}


def test_segment_without_equals_has_empty_value():
    assert parse_query("flag") == {"flag": [""]}


def test_segment_splits_only_on_first_equals():
    assert parse_query("expr=a=b=c") == {"expr": ["a=b=c"]}


def test_plus_and_percent_decoding():
    assert parse_query("q=hello+world%21&literal=%2B") == {
        "q": ["hello world!"],
        "literal": ["+"],
    }


def test_percent_decoding_supports_utf8_text():
    assert parse_query("word=caf%C3%A9&symbol=%E2%9C%93") == {
        "word": ["café"],
        "symbol": ["✓"],
    }


def test_repeated_keys_accumulate_values_in_order():
    assert parse_query("tag=python&tag=pytest&tag=review") == {
        "tag": ["python", "pytest", "review"]
    }


def test_key_insertion_order_uses_first_occurrence():
    parsed = parse_query("b=1&a=2&b=3&c=4")
    assert list(parsed.keys()) == ["b", "a", "c"]


def test_empty_keys_and_empty_values_are_allowed():
    assert parse_query("=empty-key&blank=&=") == {
        "": ["empty-key", ""],
        "blank": [""],
    }


@pytest.mark.parametrize("query", ["bad=%", "bad=%A", "bad=%GG", "bad=%1x"])
def test_malformed_percent_escape_raises_value_error(query):
    with pytest.raises(ValueError):
        parse_query(query)


def test_invalid_utf8_percent_bytes_raise_unicode_decode_error():
    with pytest.raises(UnicodeDecodeError):
        parse_query("bad=%FF")


def test_non_string_query_raises_type_error():
    with pytest.raises(TypeError):
        parse_query(123)
