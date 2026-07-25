import pytest

from solution import simplify_path


def test_absolute_path_collapses_slashes_and_dots():
    assert simplify_path("/a//b/./c/") == "/a/b/c"


def test_absolute_parent_components_do_not_go_above_root():
    assert simplify_path("/a/../../b") == "/b"


def test_absolute_root_like_inputs_normalize_to_root():
    assert simplify_path("///./../") == "/"


def test_relative_parent_removes_previous_normal_component():
    assert simplify_path("a/b/../c") == "a/c"


def test_relative_leading_parent_components_are_preserved():
    assert simplify_path("../../a") == "../../a"


def test_relative_preserved_parent_not_removed_by_later_normal_component():
    assert simplify_path("../a/..") == ".."


def test_empty_relative_path_returns_dot():
    assert simplify_path("") == "."


def test_relative_only_ignored_components_returns_dot():
    assert simplify_path("././") == "."


def test_dot_containing_names_are_ordinary_components():
    assert simplify_path("/.../.hidden/a..b/..") == "/.../.hidden"


def test_trailing_slashes_removed_from_relative_result():
    assert simplify_path("a/b///") == "a/b"


def test_non_string_path_raises_type_error():
    with pytest.raises(TypeError):
        simplify_path(None)
