import pytest

from solution import canonicalize_path


def test_absolute_removes_repeated_slashes_dot_and_trailing_slash():
    assert canonicalize_path("/usr//local/./bin/") == "/usr/local/bin"


def test_absolute_parent_components_remove_previous_components():
    assert canonicalize_path("/a/b/../../c") == "/c"


def test_absolute_parent_components_cannot_go_above_root():
    assert canonicalize_path("/../../a") == "/a"


def test_absolute_root_remains_root():
    assert canonicalize_path("/") == "/"


def test_empty_string_is_relative_current_directory():
    assert canonicalize_path("") == "."


def test_relative_removes_repeated_slashes_dot_and_trailing_slash():
    assert canonicalize_path("a//b/./c/") == "a/b/c"


def test_relative_parent_components_remove_previous_normal_components():
    assert canonicalize_path("a/b/../c") == "a/c"


def test_relative_leading_parent_components_are_preserved():
    assert canonicalize_path("../../a/../b") == "../../b"


def test_relative_path_collapsing_to_empty_returns_dot():
    assert canonicalize_path("a/..") == "."


def test_relative_parent_after_preserved_parent_is_preserved():
    assert canonicalize_path("../a/../../b") == "../../b"


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        canonicalize_path(None)
