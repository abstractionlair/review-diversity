import pytest

from solution import resolve_build_order


def test_empty_mapping_returns_empty_list():
    assert resolve_build_order({}) == []


def test_independent_targets_are_returned_in_lexicographic_order():
    dependencies = {"beta": [], "alpha": [], "gamma": []}
    assert resolve_build_order(dependencies) == ["alpha", "beta", "gamma"]


def test_prerequisites_come_before_dependents_in_a_chain():
    dependencies = {
        "package": ["compile"],
        "compile": ["generate"],
        "generate": [],
    }
    assert resolve_build_order(dependencies) == ["generate", "compile", "package"]


def test_prerequisite_only_nodes_are_included_once():
    dependencies = {
        "app": ["lib"],
        "tests": ["lib"],
    }
    assert resolve_build_order(dependencies) == ["lib", "app", "tests"]


def test_lexicographic_choice_is_recomputed_after_each_build():
    dependencies = {
        "eat": ["cook"],
        "cook": ["prep", "shop"],
        "prep": ["shop"],
        "shop": [],
        "clean": [],
    }
    assert resolve_build_order(dependencies) == ["clean", "shop", "prep", "cook", "eat"]


def test_duplicate_prerequisites_are_treated_as_one_dependency():
    dependencies = {
        "app": ["lib", "lib", "lib"],
        "lib": [],
    }
    assert resolve_build_order(dependencies) == ["lib", "app"]


def test_prerequisite_collections_may_be_non_list_iterables():
    dependencies = {
        "deploy": ("build", "test"),
        "build": (),
        "test": ("build",),
    }
    assert resolve_build_order(dependencies) == ["build", "test", "deploy"]


def test_cycle_raises_value_error():
    dependencies = {
        "a": ["b"],
        "b": ["c"],
        "c": ["a"],
    }
    with pytest.raises(ValueError):
        resolve_build_order(dependencies)


def test_self_dependency_raises_value_error():
    with pytest.raises(ValueError):
        resolve_build_order({"a": ["a"]})


@pytest.mark.parametrize(
    "bad_dependencies",
    [
        [("a", [])],
        {1: []},
        {"a": "b"},
        {"a": b"b"},
        {"a": None},
        {"a": [object()]},
    ],
)
def test_invalid_inputs_raise_type_error(bad_dependencies):
    with pytest.raises(TypeError):
        resolve_build_order(bad_dependencies)
