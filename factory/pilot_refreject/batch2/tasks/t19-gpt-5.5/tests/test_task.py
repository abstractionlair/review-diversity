import pytest

from solution import normalize_posix_path


def test_rejects_non_string_input():
    with pytest.raises(TypeError):
        normalize_posix_path(123)


def test_empty_string_normalizes_to_current_directory():
    assert normalize_posix_path("") == "."


def test_root_and_repeated_root_slashes_normalize_to_single_root():
    assert normalize_posix_path("/") == "/"
    assert normalize_posix_path("////") == "/"


def test_ignores_current_directory_components_and_repeated_slashes():
    assert normalize_posix_path("a//./b///c/.") == "a/b/c"


def test_removes_trailing_slash_from_non_root_result():
    assert normalize_posix_path("/a/b/") == "/a/b"
    assert normalize_posix_path("a/b/") == "a/b"


def test_absolute_parent_components_cannot_go_above_root():
    assert normalize_posix_path("/a/b/../../..") == "/"


def test_absolute_parent_components_remove_previous_normal_components():
    assert normalize_posix_path("/a/b/../c") == "/a/c"


def test_relative_parent_components_are_preserved_when_unmatched():
    assert normalize_posix_path("../../a") == "../../a"


def test_relative_parent_components_cancel_previous_normal_components():
    assert normalize_posix_path("a/b/../c") == "a/c"


def test_relative_path_with_mixed_unmatched_and_matched_parents():
    assert normalize_posix_path("a/../../b") == "../b"


def test_only_dot_components_in_relative_path_return_current_directory():
    assert normalize_posix_path("././.") == "."


def test_ordinary_components_resembling_dots_are_preserved():
    assert normalize_posix_path("/.../..hidden/../a.b") == "/.../a.b"
