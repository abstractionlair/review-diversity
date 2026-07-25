import pytest

from solution import schedule_batches


def test_empty_mapping_returns_empty_list():
    assert schedule_batches({}) == []


def test_independent_tasks_are_in_one_sorted_batch():
    deps = {"beta": [], "alpha": (), "gamma": []}
    assert schedule_batches(deps) == [["alpha", "beta", "gamma"]]


def test_simple_chain_is_scheduled_in_dependency_order():
    deps = {
        "deploy": ["test"],
        "test": ["build"],
        "build": [],
    }
    assert schedule_batches(deps) == [["build"], ["test"], ["deploy"]]


def test_missing_dependency_key_is_treated_as_root_task():
    deps = {"package": ["compile"]}
    assert schedule_batches(deps) == [["compile"], ["package"]]


def test_batches_use_only_dependencies_from_earlier_batches():
    deps = {
        "A": ["B", "C"],
        "B": ["D"],
        "C": ["D"],
        "D": [],
    }
    assert schedule_batches(deps) == [["D"], ["B", "C"], ["A"]]


def test_duplicate_dependency_names_have_no_extra_effect():
    deps = {"app": ["lib", "lib", "lib"], "lib": []}
    assert schedule_batches(deps) == [["lib"], ["app"]]


def test_general_iterable_dependency_values_are_accepted():
    def dependency_generator():
        yield "base"

    deps = {"derived": dependency_generator(), "base": []}
    assert schedule_batches(deps) == [["base"], ["derived"]]


@pytest.mark.parametrize(
    "deps",
    [
        {"a": ["b"], "b": ["c"], "c": ["a"]},
        {"a": ["a"]},
    ],
)
def test_cycles_raise_value_error(deps):
    with pytest.raises(ValueError):
        schedule_batches(deps)


@pytest.mark.parametrize("bad_input", [None, [("a", [])], "not a mapping"])
def test_dependencies_argument_must_be_mapping(bad_input):
    with pytest.raises(TypeError):
        schedule_batches(bad_input)


@pytest.mark.parametrize(
    "deps",
    [
        {1: []},
        {"a": [1]},
    ],
)
def test_task_and_dependency_names_must_be_strings(deps):
    with pytest.raises(TypeError):
        schedule_batches(deps)


@pytest.mark.parametrize(
    "deps",
    [
        {"a": "bc"},
        {"a": b"bc"},
        {"a": None},
        {"a": 5},
    ],
)
def test_dependency_values_must_be_non_string_iterables(deps):
    with pytest.raises(TypeError):
        schedule_batches(deps)


def test_input_mapping_and_dependency_lists_are_not_mutated():
    deps = {"a": ["b"], "b": []}
    original = {key: list(value) for key, value in deps.items()}

    schedule_batches(deps)

    assert deps == original
