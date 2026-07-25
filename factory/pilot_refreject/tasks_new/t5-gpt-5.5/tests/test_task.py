import pytest

from solution import normalize_path


def test_absolute_path_collapses_slashes_dots_and_trailing_slash():
    assert normalize_path("/a//b/./c/") == "/a/b/c"


def test_absolute_parent_components_cannot_go_above_root():
    assert normalize_path("/a/b/../../..") == "/"


def test_relative_parent_component_removes_previous_normal_component():
    assert normalize_path("a/b/../c") == "a/c"


def test_relative_leading_parent_components_are_preserved():
    assert normalize_path("../a/../../b") == "../../b"


def test_empty_string_normalizes_to_current_directory():
    assert normalize_path("") == "."


def test_relative_only_dots_and_separators_normalizes_to_current_directory():
    assert normalize_path("././") == "."


def test_absolute_only_root_dots_and_parents_normalizes_to_root():
    assert normalize_path("///./../") == "/"


def test_dot_like_component_names_are_not_special():
    assert normalize_path("a/..././..hidden/..") == "a/..."


def test_relative_trailing_slash_is_removed():
    assert normalize_path("a/b/") == "a/b"


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        normalize_path(123)
