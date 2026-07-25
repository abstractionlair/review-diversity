import pytest

from solution import build_order_batches


def test_empty_dependencies_returns_empty_list():
    assert build_order_batches({}) == []


def test_single_item_without_prerequisites():
    assert build_order_batches({"app": []}) == [["app"]]


def test_independent_items_are_sorted_in_one_batch():
    deps = {"zeta": [], "alpha": [], "middle": []}
    assert build_order_batches(deps) == [["alpha", "middle", "zeta"]]


def test_linear_dependency_chain_creates_separate_batches():
    deps = {"app": ["lib"], "lib": ["core"], "core": []}
    assert build_order_batches(deps) == [["core"], ["lib"], ["app"]]


def test_missing_prerequisite_is_included_as_root_item():
    deps = {"app": ["lib"]}
    assert build_order_batches(deps) == [["lib"], ["app"]]


def test_batches_include_all_currently_available_items_sorted():
    deps = {
        "package": ["compile", "docs"],
        "compile": ["parse", "typecheck"],
        "docs": ["parse"],
        "parse": [],
        "typecheck": [],
    }
    assert build_order_batches(deps) == [
        ["parse", "typecheck"],
        ["compile", "docs"],
        ["package"],
    ]


def test_duplicate_prerequisites_are_ignored():
    deps = {"app": ["lib", "lib"], "lib": []}
    assert build_order_batches(deps) == [["lib"], ["app"]]


def test_direct_self_dependency_raises_value_error():
    with pytest.raises(ValueError):
        build_order_batches({"a": ["a"]})


def test_longer_cycle_raises_value_error():
    with pytest.raises(ValueError):
        build_order_batches({"a": ["b"], "b": ["c"], "c": ["a"]})


def test_dependencies_must_be_dict():
    with pytest.raises(TypeError):
        build_order_batches([("a", [])])


def test_keys_values_and_prerequisites_must_have_required_types():
    with pytest.raises(TypeError):
        build_order_batches({1: []})

    with pytest.raises(TypeError):
        build_order_batches({"a": ("b",)})

    with pytest.raises(TypeError):
        build_order_batches({"a": [object()]})


def test_input_is_not_mutated():
    deps = {"app": ["lib", "lib"], "lib": []}
    original_app_list = list(deps["app"])
    result = build_order_batches(deps)

    assert result == [["lib"], ["app"]]
    assert deps == {"app": original_app_list, "lib": []}
