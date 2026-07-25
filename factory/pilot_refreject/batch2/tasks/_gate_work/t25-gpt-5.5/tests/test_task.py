import pytest

from solution import normalize_unix_path


def test_empty_string_normalizes_to_dot():
    assert normalize_unix_path("") == "."


def test_absolute_root_and_ignored_parent_at_root():
    assert normalize_unix_path("/.././..//") == "/"


def test_multiple_separators_and_trailing_slash_removed():
    assert normalize_unix_path("///usr//local/bin///") == "/usr/local/bin"


def test_dot_components_are_ignored_in_relative_path():
    assert normalize_unix_path("./a/./b/.") == "a/b"


def test_parent_removes_previous_normal_component_absolute():
    assert normalize_unix_path("/a/b/../c") == "/a/c"


def test_parent_removes_previous_normal_component_relative():
    assert normalize_unix_path("a/b/../../c") == "c"


def test_excess_relative_parent_components_are_preserved():
    assert normalize_unix_path("../../a/../b") == "../../b"


def test_preserved_leading_parent_not_removed_by_later_parent():
    assert normalize_unix_path("../a/../..") == "../.."


def test_special_only_exact_dot_and_dotdot():
    assert normalize_unix_path(".../.hidden/a.b/..") == ".../.hidden"


def test_relative_path_all_ignorable_components_returns_dot():
    assert normalize_unix_path("a/..//./") == "."


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        normalize_unix_path(None)
