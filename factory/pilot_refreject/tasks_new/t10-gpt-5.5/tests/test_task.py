import pytest

from solution import normalize_unix_path


def test_rejects_non_string_input():
    with pytest.raises(TypeError):
        normalize_unix_path(["a", "b"])


def test_empty_relative_path_normalizes_to_dot():
    assert normalize_unix_path("") == "."


def test_only_slashes_normalize_to_root():
    assert normalize_unix_path("/") == "/"
    assert normalize_unix_path("////") == "/"


def test_repeated_and_trailing_slashes_are_collapsed():
    assert normalize_unix_path("a//b///c/") == "a/b/c"


def test_current_directory_components_are_ignored():
    assert normalize_unix_path("./a/./b/.") == "a/b"


def test_relative_parent_removes_previous_ordinary_component():
    assert normalize_unix_path("a/b/../c") == "a/c"


def test_relative_parent_resolution_can_leave_dot():
    assert normalize_unix_path("a/b/../..") == "."


def test_leading_and_excess_relative_parents_are_preserved():
    assert normalize_unix_path("../../a") == "../../a"
    assert normalize_unix_path("a/../../b") == "../b"


def test_absolute_parent_at_root_is_ignored():
    assert normalize_unix_path("/../a") == "/a"


def test_absolute_parent_removes_previous_component():
    assert normalize_unix_path("/a/b/../../c") == "/c"


def test_dot_like_names_are_ordinary_components():
    assert normalize_unix_path("./.../.hidden/~/..") == ".../.hidden"
