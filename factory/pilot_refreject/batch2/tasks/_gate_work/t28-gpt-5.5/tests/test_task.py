import pytest

from solution import parse_query_string


def test_empty_input_returns_empty_dict():
    assert parse_query_string("") == {}


def test_only_separators_and_leading_question_mark_return_empty_dict():
    assert parse_query_string("?&&;;") == {}


def test_basic_pairs_and_leading_question_mark_are_parsed():
    assert parse_query_string("?name=alice&city=paris") == {
        "name": ["alice"],
        "city": ["paris"],
    }


def test_missing_equals_empty_value_and_empty_key_are_handled():
    assert parse_query_string("flag&a=&=blank") == {
        "flag": [""],
        "a": [""],
        "": ["blank"],
    }


def test_only_first_equals_sign_splits_field():
    assert parse_query_string("token=a=b=c") == {"token": ["a=b=c"]}


def test_repeated_keys_accumulate_values_in_order():
    assert parse_query_string("a=1&a=2&b=3&a=4") == {
        "a": ["1", "2", "4"],
        "b": ["3"],
    }


def test_ampersand_semicolon_repeated_and_trailing_separators_are_supported():
    assert parse_query_string("a=1;b=2&&c=3;") == {
        "a": ["1"],
        "b": ["2"],
        "c": ["3"],
    }


def test_plus_sign_decodes_to_space_in_keys_and_values():
    assert parse_query_string("first+name=Ada+Lovelace") == {
        "first name": ["Ada Lovelace"],
    }


def test_percent_decoding_supports_utf8_text():
    assert parse_query_string("name=J%C3%B6rg&mark=%E2%9C%93") == {
        "name": ["Jörg"],
        "mark": ["✓"],
    }


@pytest.mark.parametrize("query", ["bad=%", "bad=%0", "bad=%GG", "bad=%G0"])
def test_invalid_percent_escape_raises_value_error(query):
    with pytest.raises(ValueError):
        parse_query_string(query)


def test_invalid_percent_encoded_utf8_raises_value_error():
    with pytest.raises(ValueError):
        parse_query_string("bad=%FF")


@pytest.mark.parametrize("query", [None, b"a=1", 123])
def test_non_string_input_raises_type_error(query):
    with pytest.raises(TypeError):
        parse_query_string(query)
