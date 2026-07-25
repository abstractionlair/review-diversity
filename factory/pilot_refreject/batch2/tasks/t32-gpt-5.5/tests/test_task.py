import pytest

from solution import normalize_posix_path


def test_preserves_already_normal_relative_path():
    assert normalize_posix_path("alpha/beta/gamma") == "alpha/beta/gamma"


def test_collapses_repeated_slashes_dots_and_trailing_slash_in_relative_path():
    assert normalize_posix_path("a//b/./c/") == "a/b/c"


def test_absolute_parent_components_cannot_go_above_root():
    assert normalize_posix_path("/a/../..") == "/"


def test_absolute_parent_at_root_is_ignored_before_normal_component():
    assert normalize_posix_path("/../a") == "/a"


def test_relative_parent_components_are_preserved_when_they_cannot_cancel():
    assert normalize_posix_path("../a/../../b") == "../../b"


def test_relative_parent_component_cancels_previous_normal_component():
    assert normalize_posix_path("a/b/../c") == "a/c"


def test_dot_like_names_other_than_exact_dot_or_dotdot_are_preserved():
    assert normalize_posix_path("a/.../.hidden/..hidden/.") == "a/.../.hidden/..hidden"


def test_relative_path_with_all_components_removed_returns_dot():
    assert normalize_posix_path("./a/..") == "."


def test_multiple_leading_slashes_normalize_to_one_absolute_root_marker():
    assert normalize_posix_path("//foo//bar/") == "/foo/bar"


def test_non_string_path_raises_type_error():
    with pytest.raises(TypeError):
        normalize_posix_path(["a", "b"])


def test_empty_string_raises_value_error():
    with pytest.raises(ValueError):
        normalize_posix_path("")
