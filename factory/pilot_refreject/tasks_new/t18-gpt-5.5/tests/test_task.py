import pytest

from solution import parse_query_string


def test_empty_query_returns_empty_dict():
    assert parse_query_string("") == {}


def test_single_leading_question_mark_is_ignored():
    assert parse_query_string("?a=1&b=2") == {"a": ["1"], "b": ["2"]}


def test_question_mark_alone_returns_empty_dict():
    assert parse_query_string("?") == {}


def test_repeated_keys_preserve_value_order():
    assert parse_query_string("a=1&a=2&a=3") == {"a": ["1", "2", "3"]}


def test_empty_segments_are_ignored():
    assert parse_query_string("&a=1&&b=2&") == {"a": ["1"], "b": ["2"]}


def test_missing_equals_sign_means_empty_value():
    assert parse_query_string("flag&name=alice") == {"flag": [""], "name": ["alice"]}


def test_empty_keys_and_empty_values_are_allowed():
    assert parse_query_string("=x&empty=&=") == {"": ["x", ""], "empty": [""]}


def test_only_first_equals_sign_splits_key_from_value():
    assert parse_query_string("token=a=b=c") == {"token": ["a=b=c"]}


def test_plus_and_percent_decoding_support_utf8():
    assert parse_query_string("name=Alice+Smith&city=S%C3%A3o+Paulo") == {
        "name": ["Alice Smith"],
        "city": ["São Paulo"],
    }


def test_percent_encoded_delimiters_do_not_split_parameters():
    assert parse_query_string("a%26b=c%3Dd") == {"a&b": ["c=d"]}


@pytest.mark.parametrize("query", ["bad=%", "bad=%2", "bad=%GG", "%X0=value"])
def test_malformed_percent_escape_raises_value_error(query):
    with pytest.raises(ValueError):
        parse_query_string(query)


def test_percent_escape_invalid_utf8_raises_value_error():
    with pytest.raises(ValueError):
        parse_query_string("bad=%E2%28%A1")


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_query_string(123)
