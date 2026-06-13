import pytest

from solution import normalize_path


def test_absolute_path_collapses_slashes_and_dots():
    assert normalize_path("/foo//bar/./baz/") == "/foo/bar/baz"


def test_relative_path_collapses_slashes_and_dots():
    assert normalize_path("foo//./bar/") == "foo/bar"


def test_parent_component_removes_previous_component():
    assert normalize_path("/foo/bar/../baz") == "/foo/baz"


def test_absolute_parent_components_cannot_go_above_root():
    assert normalize_path("/../../a/..") == "/"


def test_relative_parent_components_are_preserved_when_unmatched():
    assert normalize_path("../../a") == "../../a"


def test_relative_parent_components_cancel_only_normal_components():
    assert normalize_path("a/b/../../c") == "c"


def test_relative_parent_after_unmatched_parent_preserves_unmatched_parent():
    assert normalize_path("../a/..") == ".."


def test_empty_string_normalizes_to_current_directory():
    assert normalize_path("") == "."


def test_relative_path_with_only_dots_and_slashes_normalizes_to_current_directory():
    assert normalize_path("././") == "."


def test_root_and_repeated_slashes_normalize_to_root():
    assert normalize_path("////") == "/"


def test_dot_like_component_names_are_preserved_verbatim():
    assert normalize_path("a/..hidden/./b/...") == "a/..hidden/b/..."


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        normalize_path(None)
