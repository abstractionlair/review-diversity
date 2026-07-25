import pytest

from solution import plan_build_batches


def test_empty_dependency_graph_returns_empty_list():
    assert plan_build_batches({}) == []


def test_independent_targets_are_returned_in_one_sorted_batch():
    deps = {
        "zeta": set(),
        "alpha": set(),
        "middle": set(),
    }

    assert plan_build_batches(deps) == [["alpha", "middle", "zeta"]]


def test_simple_chain_creates_one_target_per_batch():
    deps = {
        "package": {"compile"},
        "compile": {"generate"},
        "generate": set(),
    }

    assert plan_build_batches(deps) == [["generate"], ["compile"], ["package"]]


def test_prerequisite_only_targets_are_included_as_roots():
    deps = {
        "app": {"lib", "config"},
        "lib": {"compiler"},
    }

    assert plan_build_batches(deps) == [["compiler", "config"], ["lib"], ["app"]]


def test_each_batch_contains_all_currently_buildable_targets():
    deps = {
        "deploy": {"build", "test"},
        "build": {"compile"},
        "test": {"compile"},
        "compile": set(),
        "docs": set(),
    }

    assert plan_build_batches(deps) == [["compile", "docs"], ["build", "test"], ["deploy"]]


def test_shared_prerequisite_appears_exactly_once():
    deps = {
        "left": {"root"},
        "right": {"root"},
    }

    batches = plan_build_batches(deps)
    flattened = [name for batch in batches for name in batch]

    assert flattened.count("root") == 1


def test_input_mapping_and_sets_are_not_mutated():
    deps = {
        "app": {"lib"},
        "lib": set(),
    }
    original = {name: set(prereqs) for name, prereqs in deps.items()}

    plan_build_batches(deps)

    assert deps == original


def test_cycle_raises_value_error_with_cycle_message():
    deps = {
        "a": {"b"},
        "b": {"c"},
        "c": {"a"},
    }

    with pytest.raises(ValueError, match="cycle"):
        plan_build_batches(deps)


def test_self_cycle_raises_value_error_with_cycle_message():
    deps = {
        "a": {"a"},
    }

    with pytest.raises(ValueError, match="cycle"):
        plan_build_batches(deps)
