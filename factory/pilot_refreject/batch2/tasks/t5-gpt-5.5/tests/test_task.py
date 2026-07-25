import pytest

from solution import normalize_path


def test_absolute_collapses_repeated_slashes_and_dot_segments():
    assert normalize_path("/a//./b///c") == "/a/b/c"


def test_absolute_parent_navigation_removes_previous_segments():
    assert normalize_path("/alpha/beta/../gamma") == "/alpha/gamma"


def test_absolute_parent_navigation_cannot_go_above_root():
    assert normalize_path("/../../alpha/../beta") == "/beta"


def test_relative_parent_navigation_removes_previous_normal_segments():
    assert normalize_path("alpha/beta/../gamma/..") == "alpha"


def test_relative_unmatched_parent_segments_are_preserved():
    assert normalize_path("../../alpha/../beta") == "../../beta"


def test_relative_parent_after_preserved_parent_is_preserved():
    assert normalize_path("../alpha/../../beta") == "../../beta"


def test_empty_and_dot_only_relative_paths_return_dot():
    assert normalize_path("") == "."
    assert normalize_path(".") == "."
    assert normalize_path("././") == "."


def test_absolute_paths_with_no_remaining_segments_return_root():
    assert normalize_path("/") == "/"
    assert normalize_path("/.") == "/"
    assert normalize_path("/alpha/..") == "/"


def test_trailing_slash_is_removed_except_for_root():
    assert normalize_path("alpha/beta/") == "alpha/beta"
    assert normalize_path("/alpha/beta/") == "/alpha/beta"
    assert normalize_path("////") == "/"


def test_dotlike_segment_names_are_preserved():
    assert normalize_path("/.../.hidden/a..b/../file") == "/.../.hidden/file"


def test_type_error_for_non_string_path():
    with pytest.raises(TypeError):
        normalize_path(None)
