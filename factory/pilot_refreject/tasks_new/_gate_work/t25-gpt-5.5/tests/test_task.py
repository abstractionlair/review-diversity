import pytest

from solution import parse_query_string


def test_empty_query_returns_empty_dict():
    assert parse_query_string("") == {}
    assert parse_query_string("?") == {}


def test_one_leading_question_mark_is_removed_only_once():
    assert parse_query_string("?a=1") == {"a": ["1"]}
    assert parse_query_string("??a=1") == {"?a": ["1"]}


def test_empty_fields_are_ignored():
    assert parse_query_string("&a=1&&b=2&") == {"a": ["1"], "b": ["2"]}


def test_field_without_equals_has_empty_value():
    assert parse_query_string("flag") == {"flag": [""]}


def test_split_occurs_only_at_first_equals_sign():
    assert parse_query_string("expr=a=b=c") == {"expr": ["a=b=c"]}


def test_empty_names_and_empty_values_are_allowed():
    assert parse_query_string("=empty-name&blank=&=") == {
        "": ["empty-name", ""],
        "blank": [""],
    }


def test_duplicate_names_preserve_value_order():
    assert parse_query_string("tag=python&tag=testing&tag=review") == {
        "tag": ["python", "testing", "review"]
    }


def test_plus_decodes_to_space_in_names_and_values():
    assert parse_query_string("first+name=Ada+Lovelace") == {
        "first name": ["Ada Lovelace"]
    }


def test_percent_decoding_handles_utf8_and_encoded_separators():
    assert parse_query_string("caf%C3%A9=cr%C3%A8me%20br%C3%BBl%C3%A9e&a%26b=x%3Dy") == {
        "café": ["crème brûlée"],
        "a&b": ["x=y"],
    }


def test_literal_unicode_characters_are_preserved():
    assert parse_query_string("emoji=☃&city=Zürich") == {
        "emoji": ["☃"],
        "city": ["Zürich"],
    }


def test_malformed_percent_escape_raises_value_error():
    with pytest.raises(ValueError):
        parse_query_string("bad=%G1")


def test_incomplete_percent_escape_raises_value_error():
    with pytest.raises(ValueError):
        parse_query_string("bad=%A")


def test_invalid_utf8_percent_bytes_raise_value_error():
    with pytest.raises(ValueError):
        parse_query_string("bad=%FF")


def test_non_string_query_raises_type_error():
    with pytest.raises(TypeError):
        parse_query_string(123)
