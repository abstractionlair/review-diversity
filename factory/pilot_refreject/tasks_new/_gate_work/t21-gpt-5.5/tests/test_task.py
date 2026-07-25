import pytest

from solution import schedule_tasks


def test_empty_tasks_returns_empty_list():
    assert schedule_tasks([], []) == []


def test_no_dependencies_preserves_original_order():
    assert schedule_tasks(["write", "review", "merge"], []) == ["write", "review", "merge"]


def test_simple_dependency_chain_is_scheduled_correctly():
    tasks = ["cook", "shop", "eat"]
    dependencies = [("shop", "cook"), ("cook", "eat")]
    assert schedule_tasks(tasks, dependencies) == ["shop", "cook", "eat"]


def test_ties_are_broken_by_original_task_order():
    tasks = ["setup", "lint", "build", "test"]
    dependencies = [("setup", "build"), ("setup", "test")]
    assert schedule_tasks(tasks, dependencies) == ["setup", "lint", "build", "test"]


def test_duplicate_dependency_pairs_are_ignored():
    tasks = ["a", "b", "c"]
    dependencies = [("a", "b"), ("a", "b"), ("b", "c")]
    assert schedule_tasks(tasks, dependencies) == ["a", "b", "c"]


def test_dependencies_can_be_supplied_out_of_order():
    tasks = ["a", "b", "c", "d"]
    dependencies = [("c", "d"), ("a", "b"), ("b", "c")]
    assert schedule_tasks(tasks, dependencies) == ["a", "b", "c", "d"]


def test_unknown_task_in_dependency_raises_value_error():
    with pytest.raises(ValueError):
        schedule_tasks(["a", "b"], [("a", "c")])


def test_duplicate_task_names_raise_value_error():
    with pytest.raises(ValueError):
        schedule_tasks(["a", "b", "a"], [])


def test_self_dependency_raises_value_error():
    with pytest.raises(ValueError):
        schedule_tasks(["a"], [("a", "a")])


def test_longer_dependency_cycle_raises_value_error():
    with pytest.raises(ValueError):
        schedule_tasks(["a", "b", "c"], [("a", "b"), ("b", "c"), ("c", "a")])


def test_tasks_must_be_list_of_strings():
    with pytest.raises(TypeError):
        schedule_tasks(("a", "b"), [])

    with pytest.raises(TypeError):
        schedule_tasks(["a", 1], [])


def test_dependencies_must_be_list_of_string_pairs():
    with pytest.raises(TypeError):
        schedule_tasks(["a"], ())

    with pytest.raises(TypeError):
        schedule_tasks(["a", "b"], [["a", "b"]])

    with pytest.raises(TypeError):
        schedule_tasks(["a", "b"], [("a", "b", "c")])

    with pytest.raises(TypeError):
        schedule_tasks(["a", "b"], [("a", 2)])
