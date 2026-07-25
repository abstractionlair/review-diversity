import pytest

from solution import topological_batches


def test_empty_dependency_graph_returns_empty_list():
    assert topological_batches({}) == []


def test_independent_tasks_are_in_single_sorted_batch():
    dependencies = {"beta": [], "alpha": [], "gamma": []}
    assert topological_batches(dependencies) == [["alpha", "beta", "gamma"]]


def test_linear_dependencies_create_one_item_batches():
    dependencies = {
        "deploy": ["package"],
        "package": ["build"],
        "build": ["checkout"],
    }
    assert topological_batches(dependencies) == [
        ["checkout"],
        ["build"],
        ["package"],
        ["deploy"],
    ]


def test_branching_dependencies_are_grouped_and_sorted():
    dependencies = {
        "deploy": ["build", "test"],
        "test": ["checkout"],
        "build": ["checkout"],
    }
    assert topological_batches(dependencies) == [
        ["checkout"],
        ["build", "test"],
        ["deploy"],
    ]


def test_prerequisites_that_are_not_keys_are_included():
    dependencies = {
        "compile": ["checkout"],
        "lint": ["checkout"],
    }
    assert topological_batches(dependencies) == [
        ["checkout"],
        ["compile", "lint"],
    ]


def test_duplicate_prerequisites_are_ignored():
    dependencies = {
        "b": ["a", "a", "a"],
        "c": ["a"],
    }
    assert topological_batches(dependencies) == [
        ["a"],
        ["b", "c"],
    ]


def test_all_available_tasks_are_in_same_batch():
    dependencies = {
        "c": ["a"],
        "d": ["b"],
        "a": [],
        "b": [],
    }
    assert topological_batches(dependencies) == [
        ["a", "b"],
        ["c", "d"],
    ]


def test_input_is_not_mutated():
    prereqs = ["a", "a"]
    dependencies = {"b": prereqs}
    original = {"b": list(prereqs)}

    result = topological_batches(dependencies)

    assert result == [["a"], ["b"]]
    assert dependencies == original
    assert prereqs == ["a", "a"]


def test_cycle_raises_value_error():
    dependencies = {
        "a": ["c"],
        "b": ["a"],
        "c": ["b"],
    }
    with pytest.raises(ValueError):
        topological_batches(dependencies)


def test_self_dependency_raises_value_error():
    with pytest.raises(ValueError):
        topological_batches({"a": ["a"]})


def test_non_dict_input_raises_type_error():
    with pytest.raises(TypeError):
        topological_batches([("a", [])])


def test_string_prerequisite_collection_raises_type_error():
    with pytest.raises(TypeError):
        topological_batches({"a": "bc"})


def test_non_iterable_prerequisite_collection_raises_type_error():
    with pytest.raises(TypeError):
        topological_batches({"a": None})


@pytest.mark.parametrize(
    "dependencies",
    [
        {1: []},
        {"a": [1]},
    ],
)
def test_non_string_task_or_prerequisite_names_raise_type_error(dependencies):
    with pytest.raises(TypeError):
        topological_batches(dependencies)
