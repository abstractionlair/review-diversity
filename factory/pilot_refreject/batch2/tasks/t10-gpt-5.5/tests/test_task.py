import pytest

from solution import dependency_batches


def test_empty_dependencies_returns_empty_list():
    assert dependency_batches({}) == []


def test_independent_items_are_first_batch_sorted():
    deps = {
        "build": [],
        "analyze": [],
        "deploy": [],
    }
    assert dependency_batches(deps) == [["analyze", "build", "deploy"]]


def test_simple_chain_creates_one_item_per_batch():
    deps = {
        "deploy": ["test"],
        "test": ["build"],
        "build": [],
    }
    assert dependency_batches(deps) == [["build"], ["test"], ["deploy"]]


def test_each_batch_contains_all_currently_processable_items():
    deps = {
        "package": ["compile"],
        "lint": ["checkout"],
        "compile": ["checkout"],
        "checkout": [],
    }
    assert dependency_batches(deps) == [["checkout"], ["compile", "lint"], ["package"]]


def test_prerequisite_only_items_are_included_as_roots():
    deps = {
        "compile": ["checkout"],
        "test": ["compile"],
    }
    assert dependency_batches(deps) == [["checkout"], ["compile"], ["test"]]


def test_duplicate_prerequisites_are_ignored():
    deps = {
        "deploy": ["test", "test", "build"],
        "test": ["build"],
        "build": [],
    }
    assert dependency_batches(deps) == [["build"], ["test"], ["deploy"]]


def test_prerequisites_must_be_in_earlier_not_same_batch():
    deps = {
        "a": [],
        "b": ["a"],
        "c": ["a"],
        "d": ["b", "c"],
    }
    assert dependency_batches(deps) == [["a"], ["b", "c"], ["d"]]


def test_self_dependency_raises_value_error_containing_cycle():
    with pytest.raises(ValueError, match="(?i)cycle"):
        dependency_batches({"a": ["a"]})


def test_multi_node_cycle_raises_value_error_containing_cycle():
    deps = {
        "a": ["c"],
        "b": ["a"],
        "c": ["b"],
    }
    with pytest.raises(ValueError, match="(?i)cycle"):
        dependency_batches(deps)
