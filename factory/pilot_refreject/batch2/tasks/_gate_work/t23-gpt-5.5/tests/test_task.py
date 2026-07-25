import pytest

from solution import canonicalize_path


def test_absolute_path_removes_redundant_components():
    assert canonicalize_path("/a//b/./c/") == "/a/b/c"


def test_relative_path_is_resolved_against_cwd():
    assert canonicalize_path("../x", "/a/b") == "/a/x"


def test_parent_components_cannot_escape_root():
    assert canonicalize_path("../../x", "/a") == "/x"


def test_empty_path_returns_normalized_cwd():
    assert canonicalize_path("", "/a/b/../c//") == "/a/c"


def test_absolute_path_ignores_cwd():
    assert canonicalize_path("/tmp", "/ignored/cwd") == "/tmp"


def test_root_result_has_no_extra_trailing_slash():
    assert canonicalize_path("/a/../") == "/"


def test_relative_dot_path_returns_normalized_cwd():
    assert canonicalize_path("././", "/a//b") == "/a/b"


def test_non_string_arguments_raise_type_error():
    with pytest.raises(TypeError):
        canonicalize_path(123, "/a")
    with pytest.raises(TypeError):
        canonicalize_path("a", None)


def test_relative_cwd_raises_value_error():
    with pytest.raises(ValueError):
        canonicalize_path("a", "relative/cwd")
