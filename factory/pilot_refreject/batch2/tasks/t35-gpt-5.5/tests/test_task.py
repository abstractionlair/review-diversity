import pytest

from solution import resolve_build_order


def test_empty_dependencies_returns_empty_list():
    assert resolve_build_order({}) == []


def test_simple_chain_orders_prerequisites_before_dependents():
    dependencies = {"app": ["lib"], "lib": ["core"], "core": []}
    assert resolve_build_order(dependencies) == ["core", "lib", "app"]


def test_prerequisite_only_node_is_included():
    dependencies = {"app": ["lib"]}
    assert resolve_build_order(dependencies) == ["lib", "app"]


def test_initial_independent_tasks_use_lexicographic_order():
    dependencies = {"b": [], "a": [], "c": []}
    assert resolve_build_order(dependencies) == ["a", "b", "c"]


def test_newly_available_tasks_use_lexicographic_order():
    dependencies = {
        "d": ["b", "c"],
        "b": ["a"],
        "c": ["a"],
        "a": [],
    }
    assert resolve_build_order(dependencies) == ["a", "b", "c", "d"]


def test_shared_prerequisite_and_later_tie_breaking():
    dependencies = {
        "app": ["lib", "config"],
        "tool": ["lib"],
        "lib": [],
        "config": [],
    }
    assert resolve_build_order(dependencies) == ["config", "lib", "app", "tool"]


def test_duplicate_prerequisites_are_treated_as_one():
    dependencies = {"app": ["lib", "lib"], "lib": []}
    assert resolve_build_order(dependencies) == ["lib", "app"]


def test_input_is_not_mutated():
    dependencies = {"b": ["a"], "c": ["a"]}
    original = {key: list(value) for key, value in dependencies.items()}

    resolve_build_order(dependencies)

    assert dependencies == original


def test_cycle_raises_value_error():
    dependencies = {"a": ["b"], "b": ["a"]}
    with pytest.raises(ValueError):
        resolve_build_order(dependencies)


def test_self_dependency_raises_value_error():
    dependencies = {"a": ["a"]}
    with pytest.raises(ValueError):
        resolve_build_order(dependencies)


def test_non_dict_input_raises_type_error():
    with pytest.raises(TypeError):
        resolve_build_order([("a", [])])


def test_non_list_prerequisites_raise_type_error():
    with pytest.raises(TypeError):
        resolve_build_order({"a": ("b",)})


@pytest.mark.parametrize(
    "dependencies",
    [
        {1: []},
        {"a": [1]},
    ],
)
def test_non_string_task_names_raise_type_error(dependencies):
    with pytest.raises(TypeError):
        resolve_build_order(dependencies)
