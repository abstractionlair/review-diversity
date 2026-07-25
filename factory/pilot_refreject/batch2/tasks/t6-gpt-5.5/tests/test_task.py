import pytest

from solution import normalize_posix_path


def test_rejects_non_string_path():
    with pytest.raises(TypeError):
        normalize_posix_path(None)


def test_empty_path_normalizes_to_current_directory():
    assert normalize_posix_path("") == "."


def test_slash_only_absolute_path_normalizes_to_root():
    assert normalize_posix_path("///") == "/"


def test_redundant_separators_dots_and_trailing_slashes_are_removed():
    assert normalize_posix_path("/a//./b/./") == "/a/b"


def test_relative_dot_only_path_normalizes_to_current_directory():
    assert normalize_posix_path("././") == "."


def test_absolute_parent_components_cannot_go_above_root():
    assert normalize_posix_path("/../../a/../b") == "/b"


def test_absolute_path_collapsing_all_components_returns_root():
    assert normalize_posix_path("/a/b/../..") == "/"


def test_relative_parent_component_pops_previous_normal_component():
    assert normalize_posix_path("a/b/../c") == "a/c"


def test_relative_path_collapsing_all_components_returns_current_directory():
    assert normalize_posix_path("a/..") == "."


def test_leading_relative_parent_components_are_preserved():
    assert normalize_posix_path("../../a") == "../../a"


def test_unresolved_relative_parent_is_not_removed_by_later_parent():
    assert normalize_posix_path("../a/../../b") == "../../b"


def test_special_component_names_are_preserved_as_ordinary_names():
    assert normalize_posix_path("a/.../..hidden/file.name") == "a/.../..hidden/file.name"
