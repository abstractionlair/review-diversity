import pytest

from solution import build_schedule


def test_empty_dependencies_return_empty_schedule():
    assert build_schedule({}) == []


def test_independent_tasks_are_in_one_sorted_layer():
    deps = {"banana": [], "apple": [], "cherry": []}
    assert build_schedule(deps) == [["apple", "banana", "cherry"]]


def test_linear_chain_with_missing_root_dependency():
    deps = {
        "deploy": ["build"],
        "build": ["test"],
        "test": ["checkout"],
    }
    assert build_schedule(deps) == [["checkout"], ["test"], ["build"], ["deploy"]]


def test_parallel_layers_are_sorted_and_earliest_possible():
    deps = {
        "eat": ["cook"],
        "set_table": ["shop"],
        "clean": ["eat"],
        "cook": ["shop"],
        "shop": [],
    }
    assert build_schedule(deps) == [["shop"], ["cook", "set_table"], ["eat"], ["clean"]]


def test_missing_prerequisites_are_included_and_sorted():
    deps = {"combine": ["zeta", "alpha", "middle"]}
    assert build_schedule(deps) == [["alpha", "middle", "zeta"], ["combine"]]


def test_duplicate_prerequisites_are_ignored():
    deps = {
        "package": ["compile", "compile", "test"],
        "compile": [],
        "test": ["compile", "compile"],
    }
    assert build_schedule(deps) == [["compile"], ["test"], ["package"]]


def test_input_is_not_mutated():
    deps = {
        "b": ["a", "a"],
        "c": ["b"],
    }
    original = {key: value[:] for key, value in deps.items()}
    build_schedule(deps)
    assert deps == original


def test_cycle_raises_value_error():
    deps = {
        "a": ["c"],
        "b": ["a"],
        "c": ["b"],
    }
    with pytest.raises(ValueError):
        build_schedule(deps)


def test_self_dependency_raises_value_error():
    with pytest.raises(ValueError):
        build_schedule({"a": ["a"]})


@pytest.mark.parametrize(
    "bad_input",
    [
        None,
        [("a", [])],
        {1: []},
        {"a": "b"},
        {"a": ("b",)},
        {"a": [2]},
    ],
)
def test_invalid_inputs_raise_type_error(bad_input):
    with pytest.raises(TypeError):
        build_schedule(bad_input)
