import pytest

from solution import parse_query


def test_empty_query_returns_empty_dict():
    assert parse_query("") == {}
    assert parse_query("?") == {}


def test_simple_pairs_and_repeated_keys_preserve_value_order():
    assert parse_query("a=1&b=2&a=3") == {"a": ["1", "3"], "b": ["2"]}


def test_leading_question_mark_and_empty_fields_are_ignored():
    assert parse_query("?a=1&&b=2&") == {"a": ["1"], "b": ["2"]}


def test_missing_equals_means_empty_value():
    assert parse_query("flag&name=alice") == {"flag": [""], "name": ["alice"]}


def test_empty_keys_and_empty_values_are_allowed():
    assert parse_query("=root&a=&=") == {"": ["root", ""], "a": [""]}


def test_only_first_equals_sign_splits_field():
    assert parse_query("token=a=b=c") == {"token": ["a=b=c"]}


def test_plus_and_percent_decoding_apply_to_keys_and_values():
    assert parse_query("first+name=Alice+Smith&caf%C3%A9=au+lait") == {
        "first name": ["Alice Smith"],
        "café": ["au lait"],
    }


def test_percent_encoded_delimiters_do_not_split_or_create_fields():
    assert parse_query("a%26b=x%3Dy&plain=ok") == {
        "a&b": ["x=y"],
        "plain": ["ok"],
    }


@pytest.mark.parametrize("query", ["bad=%", "bad=%G0", "bad=%0", "%zz=value"])
def test_malformed_percent_escape_raises_value_error(query):
    with pytest.raises(ValueError):
        parse_query(query)


def test_invalid_utf8_percent_decoding_raises_value_error():
    with pytest.raises(ValueError):
        parse_query("x=%FF")


def test_non_string_query_raises_type_error():
    with pytest.raises(TypeError):
        parse_query(None)
