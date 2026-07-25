import pytest

from solution import simplify_path


def test_absolute_path_collapses_repeated_and_trailing_slashes():
    assert simplify_path("/usr//local/bin/") == "/usr/local/bin"


def test_dot_components_are_removed():
    assert simplify_path("/a/./b/./c") == "/a/b/c"


def test_absolute_parent_components_do_not_move_above_root():
    assert simplify_path("/a/b/../c/../../..") == "/"


def test_relative_parent_components_are_preserved_above_start():
    assert simplify_path("../a/../../b") == "../../b"


def test_relative_parent_component_removes_previous_normal_component():
    assert simplify_path("a/b/../c") == "a/c"


def test_relative_path_with_no_remaining_components_returns_dot():
    assert simplify_path("a/..") == "."


def test_absolute_path_with_only_slashes_returns_root():
    assert simplify_path("///") == "/"


def test_dot_prefixed_names_other_than_exact_dot_or_dotdot_are_ordinary():
    assert simplify_path("/.config/..hidden/.") == "/.config/..hidden"


def test_empty_path_raises_value_error():
    with pytest.raises(ValueError):
        simplify_path("")


def test_non_string_path_raises_type_error():
    with pytest.raises(TypeError):
        simplify_path(None)
