import time

import pytest

from solution import DynamicGraph


def test_initial_connectivity_and_empty_graph():
    graph = DynamicGraph(4)

    assert graph.connected(0, 0) is True
    assert graph.connected(3, 3) is True
    assert graph.connected(0, 1) is False
    assert graph.connected(1, 2) is False
    assert graph.connected(0, 3) is False


def test_self_loop_is_rejected_and_not_added():
    graph = DynamicGraph(3)

    assert graph.add_edge(1, 1) is False
    assert graph.connected(1, 1) is True
    assert graph.connected(1, 0) is False
    assert graph.connected(1, 2) is False

    assert graph.add_edge(1, 2) is True
    assert graph.connected(1, 2) is True


def test_add_edge_connects_components_and_is_idempotent():
    graph = DynamicGraph(3)

    assert graph.add_edge(0, 1) is True
    assert graph.connected(0, 1) is True
    assert graph.connected(1, 0) is True

    assert graph.add_edge(0, 1) is False
    assert graph.add_edge(1, 0) is False
    assert graph.connected(0, 2) is False


def test_longer_cycle_closing_edge_is_rejected():
    graph = DynamicGraph(5)

    assert graph.add_edge(0, 1) is True
    assert graph.add_edge(1, 2) is True
    assert graph.add_edge(2, 3) is True

    assert graph.connected(0, 3) is True
    assert graph.add_edge(3, 0) is False
    assert graph.add_edge(0, 2) is False

    assert graph.connected(4, 0) is False
    assert graph.add_edge(3, 4) is True
    assert graph.connected(0, 4) is True


def test_components_remain_disconnected_until_joined():
    graph = DynamicGraph(6)

    assert graph.add_edge(0, 1) is True
    assert graph.add_edge(2, 3) is True
    assert graph.add_edge(4, 5) is True

    assert graph.connected(0, 2) is False
    assert graph.connected(1, 3) is False
    assert graph.connected(0, 5) is False

    assert graph.add_edge(1, 2) is True
    assert graph.connected(0, 3) is True
    assert graph.connected(0, 5) is False

    assert graph.add_edge(3, 4) is True
    assert graph.connected(0, 5) is True


def test_spanning_tree_edges_all_succeed_without_cycles():
    n = 12
    graph = DynamicGraph(n)

    successes = 0
    for node in range(1, n):
        if graph.add_edge(node - 1, node):
            successes += 1

    assert successes == n - 1
    assert graph.connected(0, n - 1) is True
    assert graph.add_edge(0, n - 1) is False
    assert graph.add_edge(5, 10) is False


def test_rejected_cycle_does_not_prevent_later_valid_edge():
    graph = DynamicGraph(7)

    assert graph.add_edge(0, 1) is True
    assert graph.add_edge(1, 2) is True
    assert graph.add_edge(2, 0) is False

    assert graph.connected(0, 3) is False
    assert graph.add_edge(2, 3) is True
    assert graph.connected(0, 3) is True

    assert graph.connected(4, 6) is False
    assert graph.add_edge(4, 5) is True
    assert graph.add_edge(5, 6) is True
    assert graph.add_edge(3, 4) is True
    assert graph.connected(0, 6) is True


def test_zero_node_graph_and_invalid_constructor_values():
    graph = DynamicGraph(0)

    with pytest.raises(IndexError):
        graph.connected(0, 0)
    with pytest.raises(IndexError):
        graph.add_edge(0, 0)

    with pytest.raises(ValueError):
        DynamicGraph(-1)
    with pytest.raises(ValueError):
        DynamicGraph(2.5)
    with pytest.raises(ValueError):
        DynamicGraph(True)


def test_invalid_endpoint_indices_raise_index_error():
    graph = DynamicGraph(3)

    invalid_calls = [
        (graph.connected, -1, 0),
        (graph.connected, 0, -1),
        (graph.connected, 3, 0),
        (graph.connected, 0, 3),
        (graph.connected, "0", 1),
        (graph.connected, 0, False),
        (graph.add_edge, -1, 0),
        (graph.add_edge, 0, -1),
        (graph.add_edge, 3, 0),
        (graph.add_edge, 0, 3),
        (graph.add_edge, "0", 1),
        (graph.add_edge, 0, False),
    ]

    for method, u, v in invalid_calls:
        with pytest.raises(IndexError):
            method(u, v)


def test_performance_adversarial_add_edge_sequence():
    n = 4000
    target_calls = 8000
    graph = DynamicGraph(n)

    edges = []

    for i in range(0, n, 2):
        edges.append((i, i + 1))

    for i in range((n // 2) - 1):
        edges.append((2 * i + 1, 2 * i + 2))

    while len(edges) < target_calls:
        edges.append((0, n - 1))

    assert len(edges) == target_calls

    start = time.perf_counter()
    true_count = sum(1 for u, v in edges if graph.add_edge(u, v))
    elapsed = time.perf_counter() - start

    assert true_count == n - 1
    assert graph.connected(0, n - 1) is True
    assert elapsed < 2.0
