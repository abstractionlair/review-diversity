import pytest

from solution import schedule_tasks


def test_empty_task_list_returns_empty_list():
    assert schedule_tasks([], []) == []


def test_no_dependencies_returns_tasks_in_lexicographic_order():
    assert schedule_tasks(["beta", "alpha", "gamma"], []) == ["alpha", "beta", "gamma"]


def test_dependencies_are_respected_while_including_independent_tasks():
    tasks = ["eat", "shop", "cook", "clean"]
    dependencies = [("shop", "cook"), ("cook", "eat")]

    assert schedule_tasks(tasks, dependencies) == ["clean", "shop", "cook", "eat"]


def test_tie_breaking_is_applied_as_new_tasks_become_available():
    tasks = ["a", "b", "c"]
    dependencies = [("b", "a")]

    assert schedule_tasks(tasks, dependencies) == ["b", "a", "c"]


def test_task_with_multiple_prerequisites_waits_for_all_of_them():
    tasks = ["build", "lint", "test", "deploy"]
    dependencies = [("build", "test"), ("lint", "test"), ("test", "deploy")]

    assert schedule_tasks(tasks, dependencies) == ["build", "lint", "test", "deploy"]


def test_duplicate_dependency_pairs_are_treated_as_one_dependency():
    tasks = ["a", "b", "c"]
    dependencies = [("a", "b"), ("a", "b"), ("b", "c")]

    assert schedule_tasks(tasks, dependencies) == ["a", "b", "c"]


def test_duplicate_task_names_raise_value_error():
    with pytest.raises(ValueError):
        schedule_tasks(["a", "b", "a"], [])


@pytest.mark.parametrize(
    "dependencies",
    [
        [("missing", "a")],
        [("a", "missing")],
    ],
)
def test_dependency_mentioning_unknown_task_raises_value_error(dependencies):
    with pytest.raises(ValueError):
        schedule_tasks(["a"], dependencies)


@pytest.mark.parametrize(
    "tasks, dependencies",
    [
        (["a", "b", "c"], [("a", "b"), ("b", "c"), ("c", "a")]),
        (["a"], [("a", "a")]),
    ],
)
def test_cycles_raise_value_error(tasks, dependencies):
    with pytest.raises(ValueError):
        schedule_tasks(tasks, dependencies)
