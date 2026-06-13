import pytest

from solution import canonicalize_path


def test_rejects_non_string_input():
    with pytest.raises(TypeError):
        canonicalize_path(["a", "b"])


def test_empty_string_is_current_directory():
    assert canonicalize_path("") == "."


def test_absolute_root_and_only_slashes_return_root():
    assert canonicalize_path("/") == "/"
    assert canonicalize_path("////") == "/"


def test_repeated_slashes_dots_and_trailing_slash_are_removed_for_absolute_path():
    assert canonicalize_path("/a//./b///c/") == "/a/b/c"


def test_parent_components_cannot_go_above_absolute_root():
    assert canonicalize_path("/../a/../../b") == "/b"


def test_relative_parent_component_removes_previous_normal_component():
    assert canonicalize_path("a/b/../c") == "a/c"


def test_relative_parent_components_are_preserved_when_above_start():
    assert canonicalize_path("../../a") == "../../a"


def test_relative_parent_after_preserved_parent_pops_only_normal_component():
    assert canonicalize_path("../a/..") == ".."


def test_relative_path_with_only_current_directory_components_returns_dot():
    assert canonicalize_path("././") == "."


def test_components_that_are_not_exact_dot_or_dotdot_are_preserved():
    assert canonicalize_path(".../.hidden/a..") == ".../.hidden/a.."


def test_mixed_relative_path_preserves_leading_parents_and_collapses_later_normals():
    assert canonicalize_path("a/../../b/./c/..") == "../b"
