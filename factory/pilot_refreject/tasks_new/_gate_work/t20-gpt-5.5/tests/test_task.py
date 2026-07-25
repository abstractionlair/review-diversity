import pytest

from solution import normalize_path


def test_absolute_path_collapses_repeated_slashes():
    assert normalize_path("/a//b///c") == "/a/b/c"


def test_dot_components_and_trailing_slash_are_removed():
    assert normalize_path("/a/./b/.//") == "/a/b"


def test_absolute_parent_component_removes_previous_component():
    assert normalize_path("/a/b/../c") == "/a/c"


def test_absolute_parent_components_cannot_go_above_root():
    assert normalize_path("/../../a") == "/a"


def test_relative_parent_component_removes_previous_component():
    assert normalize_path("a/b/../c") == "a/c"


def test_relative_leading_parent_components_are_preserved():
    assert normalize_path("../a/../../b") == "../../b"


def test_empty_relative_path_returns_dot():
    assert normalize_path("") == "."


def test_absolute_root_and_only_slashes_return_root():
    assert normalize_path("////") == "/"


def test_relative_path_that_fully_cancels_returns_dot():
    assert normalize_path("a/..") == "."


def test_only_exact_dot_and_dotdot_components_are_special():
    assert normalize_path("a/..././b/..hidden/..") == "a/..././b"


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        normalize_path(["a", "b"])
