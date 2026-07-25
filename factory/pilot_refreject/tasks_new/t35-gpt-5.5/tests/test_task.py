import pytest

from solution import normalize_path


def test_rejects_non_string_input():
    with pytest.raises(TypeError):
        normalize_path(None)


def test_empty_string_normalizes_to_current_directory():
    assert normalize_path("") == "."


def test_root_path_remains_root():
    assert normalize_path("/") == "/"


def test_absolute_path_collapses_repeated_and_trailing_slashes():
    assert normalize_path("/usr//local/bin/") == "/usr/local/bin"


def test_dot_components_are_ignored_in_relative_path():
    assert normalize_path("a/./b/.") == "a/b"


def test_parent_component_removes_previous_normal_relative_component():
    assert normalize_path("a/b/../c") == "a/c"


def test_leading_and_excess_relative_parent_components_are_preserved():
    assert normalize_path("../a/../../b") == "../../b"


def test_absolute_parent_components_cannot_go_above_root():
    assert normalize_path("/../a/../../b") == "/b"


def test_relative_path_collapsing_to_no_components_returns_dot():
    assert normalize_path("a/..") == "."


def test_only_exact_dot_and_dotdot_components_are_special():
    assert normalize_path("a/.../..hidden/../b") == "a/.../b"
