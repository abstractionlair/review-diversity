import pytest

from solution import normalize_posix_path


def test_empty_path_returns_current_directory():
    assert normalize_posix_path("") == "."


def test_preserves_already_normal_relative_path():
    assert normalize_posix_path("a/b/c") == "a/b/c"


def test_collapses_repeated_slashes_dot_components_and_trailing_separator():
    assert normalize_posix_path("a//./b///") == "a/b"


def test_dot_only_relative_path_becomes_current_directory():
    assert normalize_posix_path("././.") == "."


def test_root_path_with_many_slashes_becomes_single_slash():
    assert normalize_posix_path("////") == "/"


def test_absolute_path_resolves_parent_components():
    assert normalize_posix_path("/a/b/../c/.") == "/a/c"


def test_absolute_path_does_not_go_above_root():
    assert normalize_posix_path("/../../a/..") == "/"


def test_relative_path_resolves_parent_components_within_path():
    assert normalize_posix_path("a/b/../../c") == "c"


def test_relative_path_preserves_leading_parent_components():
    assert normalize_posix_path("../../a") == "../../a"


def test_relative_path_preserves_parent_when_it_goes_above_start():
    assert normalize_posix_path("a/../../b") == "../b"


def test_only_exact_dot_and_dotdot_components_are_special():
    assert normalize_posix_path("..././..x/../end") == ".../end"


def test_non_string_path_raises_type_error():
    with pytest.raises(TypeError):
        normalize_posix_path(None)
