import pytest

from solution import schedule_batches


def test_empty_dependencies_returns_empty_list():
    assert schedule_batches({}) == []


def test_single_task_without_prerequisites_is_first_batch():
    assert schedule_batches({"build": []}) == [["build"]]


def test_prerequisite_only_task_is_included_before_dependent():
    assert schedule_batches({"app": ["lib"]}) == [["lib"], ["app"]]


def test_batch_members_are_sorted_lexicographically():
    result = schedule_batches({"c": ["a"], "b": ["a"], "a": []})
    assert result == [["a"], ["b", "c"]]


def test_independent_tasks_share_earliest_possible_batch():
    result = schedule_batches({"b": ["a"], "c": []})
    assert result == [["a", "c"], ["b"]]


def test_multiple_levels_and_duplicate_prerequisites():
    result = schedule_batches(
        {
            "deploy": ["test", "test", "package"],
            "package": ["build"],
            "test": ["build"],
            "build": [],
        }
    )
    assert result == [["build"], ["package", "test"], ["deploy"]]


def test_disconnected_components_are_scheduled_together_when_ready():
    result = schedule_batches(
        {
            "api": ["schema"],
            "web": ["assets"],
            "schema": [],
            "assets": [],
        }
    )
    assert result == [["assets", "schema"], ["api", "web"]]


def test_cycle_raises_value_error():
    with pytest.raises(ValueError):
        schedule_batches({"a": ["b"], "b": ["a"]})


def test_self_dependency_raises_value_error():
    with pytest.raises(ValueError):
        schedule_batches({"a": ["a"]})


@pytest.mark.parametrize(
    "bad_input",
    [
        None,
        [("a", [])],
        {1: []},
        {"a": "bc"},
        {"a": b"bc"},
        {"a": None},
        {"a": [1]},
    ],
)
def test_invalid_input_types_raise_type_error(bad_input):
    with pytest.raises(TypeError):
        schedule_batches(bad_input)
