import pytest

from solution import schedule_batches


def test_empty_tasks_returns_empty_list():
    assert schedule_batches({}) == []


def test_independent_tasks_are_single_sorted_batch():
    assert schedule_batches({"beta": [], "alpha": [], "gamma": []}) == [
        ["alpha", "beta", "gamma"]
    ]


def test_linear_dependency_chain_creates_one_task_per_batch():
    assert schedule_batches(
        {
            "deploy": ["package"],
            "package": ["build"],
            "build": ["test"],
            "test": [],
        }
    ) == [["test"], ["build"], ["package"], ["deploy"]]


def test_parallel_ready_tasks_share_a_batch():
    assert schedule_batches(
        {
            "deploy": ["build"],
            "build": ["lint", "test"],
            "lint": [],
            "test": [],
        }
    ) == [["lint", "test"], ["build"], ["deploy"]]


def test_prerequisite_only_tasks_are_included_as_root_tasks():
    assert schedule_batches(
        {
            "compile": ["generate"],
            "package": ["compile"],
        }
    ) == [["generate"], ["compile"], ["package"]]


def test_duplicate_prerequisites_are_ignored():
    assert schedule_batches(
        {
            "b": ["a", "a", "a"],
            "a": [],
        }
    ) == [["a"], ["b"]]


def test_input_is_not_mutated():
    tasks = {
        "c": ["b"],
        "b": ["a"],
        "a": [],
    }
    original = {name: prereqs[:] for name, prereqs in tasks.items()}

    schedule_batches(tasks)

    assert tasks == original


def test_cycle_raises_value_error():
    with pytest.raises(ValueError):
        schedule_batches(
            {
                "a": ["c"],
                "b": ["a"],
                "c": ["b"],
            }
        )


def test_self_dependency_raises_value_error():
    with pytest.raises(ValueError):
        schedule_batches({"a": ["a"]})


def test_non_dict_input_raises_type_error():
    with pytest.raises(TypeError):
        schedule_batches([("a", [])])


def test_non_string_task_name_raises_type_error():
    with pytest.raises(TypeError):
        schedule_batches({"a": [], 3: []})


def test_non_list_prerequisites_raise_type_error():
    with pytest.raises(TypeError):
        schedule_batches({"a": "b"})


def test_non_string_prerequisite_raises_type_error():
    with pytest.raises(TypeError):
        schedule_batches({"a": [1]})


def test_batch_order_is_deterministic_and_lexicographic():
    tasks = {
        "z": ["m"],
        "a": ["m"],
        "m": [],
        "b": ["m"],
    }

    assert schedule_batches(tasks) == [["m"], ["a", "b", "z"]]
