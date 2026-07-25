import pytest

from solution import parse_command_line


def test_basic_whitespace_splitting_and_trimming():
    assert parse_command_line("  alpha\t beta\n\ngamma  ") == ["alpha", "beta", "gamma"]


def test_empty_or_whitespace_only_input_returns_empty_list():
    assert parse_command_line("") == []
    assert parse_command_line(" \t\n ") == []


def test_single_and_double_quotes_preserve_internal_whitespace():
    assert parse_command_line("cmd \"two words\" 'three  words'") == [
        "cmd",
        "two words",
        "three  words",
    ]


def test_adjacent_quoted_and_unquoted_parts_are_concatenated():
    assert parse_command_line('pre"mid dle"post x\'\'y') == [
        "premid dlepost",
        "xy",
    ]


def test_empty_quoted_sections_create_empty_arguments():
    assert parse_command_line('"" \'\' a ""') == ["", "", "a", ""]


def test_backslash_escapes_whitespace_and_backslash_outside_quotes():
    assert parse_command_line(r"one\ two path\\name") == ["one two", r"path\name"]


def test_backslash_escapes_characters_inside_double_quotes():
    assert parse_command_line(r'echo "a\"b" "c\\d"') == [
        "echo",
        'a"b',
        r"c\d",
    ]


def test_backslash_is_literal_inside_single_quotes():
    assert parse_command_line(r"show 'a\b c'") == ["show", r"a\b c"]


def test_escaped_quotes_outside_quotes_are_literal_characters():
    assert parse_command_line(r'echo \"hi\"') == ["echo", '"hi"']


def test_unterminated_quotes_raise_value_error():
    with pytest.raises(ValueError):
        parse_command_line("'unterminated")

    with pytest.raises(ValueError):
        parse_command_line('"unterminated')


def test_trailing_backslash_escape_raises_value_error():
    with pytest.raises(ValueError):
        parse_command_line("abc\\")

    with pytest.raises(ValueError):
        parse_command_line('"abc\\')


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        parse_command_line(["not", "a", "string"])
