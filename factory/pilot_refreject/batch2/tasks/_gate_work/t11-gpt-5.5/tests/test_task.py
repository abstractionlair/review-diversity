import pytest

from solution import build_order


def test_empty_dependencies_returns_empty_list():
    assert build_order({}) == []


def test_includes_prerequisites_that_are_not_keys():
    dependencies = {
        "app": ["lib"],
        "lib": ["core"],
        "docs": [],
    }
    assert build_order(dependencies) == ["core", "docs", "lib", "app"]


def test_lexicographic_choice_among_initially_buildable_items():
    dependencies = {
        "banana": [],
        "apple": [],
        "cherry": [],
    }
    assert build_order(dependencies) == ["apple", "banana", "cherry"]


def test_lexicographic_choice_is_reapplied_after_items_become_buildable():
    dependencies = {
        "cook": ["prep", "shop"],
        "eat": ["cook"],
        "prep": [],
        "shop": [],
        "clean": ["prep"],
    }
    assert build_order(dependencies) == ["prep", "clean", "shop", "cook", "eat"]


def test_duplicate_prerequisites_are_treated_as_one_dependency():
    dependencies = {
        "deploy": ["test", "test"],
        "test": [],
    }
    assert build_order(dependencies) == ["test", "deploy"]


def test_function_does_not_mutate_input():
    dependencies = {
        "deploy": ["build", "test"],
        "test": ["build"],
        "build": [],
    }
    original_lists = {key: value[:] for key, value in dependencies.items()}

    build_order(dependencies)

    assert dependencies == original_lists


def test_cycle_raises_value_error():
    dependencies = {
        "a": ["b"],
        "b": ["c"],
        "c": ["a"],
    }
    with pytest.raises(ValueError, match="^cycle detected$"):
        build_order(dependencies)


def test_self_dependency_raises_value_error():
    with pytest.raises(ValueError, match="^cycle detected$"):
        build_order({"a": ["a"]})


def test_non_dict_input_raises_type_error():
    with pytest.raises(TypeError):
        build_order([("a", [])])


def test_non_string_key_raises_type_error():
    with pytest.raises(TypeError):
        build_order({"a": [], 3: []})


def test_non_list_value_raises_type_error():
    with pytest.raises(TypeError):
        build_order({"a": ("b",)})


def test_non_string_prerequisite_raises_type_error():
    with pytest.raises(TypeError):
        build_order({"a": ["b", 3]})
