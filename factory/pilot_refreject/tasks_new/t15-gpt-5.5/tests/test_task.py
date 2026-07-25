import pytest

from solution import normalize_path


def test_empty_path_returns_current_directory():
    assert normalize_path("") == "."


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        normalize_path(None)


def test_absolute_root_remains_root():
    assert normalize_path("/") == "/"


def test_repeated_and_trailing_slashes_are_ignored():
    assert normalize_path("a//b///c/") == "a/b/c"


def test_dot_components_are_ignored():
    assert normalize_path("./a/./b/.") == "a/b"


def test_absolute_parent_references_do_not_go_above_root():
    assert normalize_path("/../../a/../b") == "/b"


def test_relative_parent_removes_previous_component():
    assert normalize_path("a/b/../c") == "a/c"


def test_relative_leading_parent_references_are_preserved():
    assert normalize_path("../../a/b") == "../../a/b"


def test_relative_parent_after_cancellation_is_preserved():
    assert normalize_path("a/../../b") == "../b"


def test_relative_path_collapsing_to_empty_returns_current_directory():
    assert normalize_path("a/..") == "."


def test_component_names_are_case_sensitive_and_preserved():
    assert normalize_path("A/b/../C") == "A/C"
