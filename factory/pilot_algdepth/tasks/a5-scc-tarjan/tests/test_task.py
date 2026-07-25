import time

import pytest

from solution import strongly_connected_components


def test_empty_graph_returns_empty_list():
    assert strongly_connected_components(0, []) == []


def test_single_isolated_node():
    assert strongly_connected_components(1, []) == [[0]]


def test_self_loop_is_still_singleton():
    assert strongly_connected_components(3, [(1, 1)]) == [[0], [1], [2]]


def test_fully_disconnected_graph():
    assert strongly_connected_components(5, []) == [[0], [1], [2], [3], [4]]


def test_single_cycle_all_nodes_one_component():
    n = 6
    edges = [(i, (i + 1) % n) for i in range(n)]
    assert strongly_connected_components(n, edges) == [[0, 1, 2, 3, 4, 5]]


def test_dag_every_node_is_singleton():
    edges = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)]
    assert strongly_connected_components(6, edges) == [[0], [1], [2], [3], [4], [5]]


def test_duplicate_edges_do_not_change_components():
    edges = [
        (0, 1),
        (0, 1),
        (1, 0),
        (1, 0),
        (1, 2),
        (2, 3),
        (2, 3),
        (3, 2),
    ]
    assert strongly_connected_components(4, edges) == [[0, 1], [2, 3]]


def test_multiple_components_with_one_way_links_between_them():
    edges = [
        (0, 1),
        (1, 2),
        (2, 0),
        (2, 3),
        (3, 4),
        (4, 3),
        (4, 5),
        (5, 6),
        (6, 7),
        (7, 6),
    ]
    assert strongly_connected_components(8, edges) == [[0, 1, 2], [3, 4], [5], [6, 7]]


def test_canonical_order_is_by_smallest_node_not_discovery_order():
    edges = [(4, 3), (3, 4), (2, 1), (1, 2)]
    assert strongly_connected_components(5, edges) == [[0], [1, 2], [3, 4]]


def test_invalid_n_and_edge_endpoints_raise_value_error():
    with pytest.raises(ValueError):
        strongly_connected_components(-1, [])

    with pytest.raises(ValueError):
        strongly_connected_components(3, [(0, 3)])

    with pytest.raises(ValueError):
        strongly_connected_components(3, [(-1, 0)])


def test_large_cycle_performance_and_correctness():
    n = 5000
    edges = [(i, (i + 1) % n) for i in range(n)]

    start = time.perf_counter()
    result = strongly_connected_components(n, edges)
    elapsed = time.perf_counter() - start

    assert result == [list(range(n))]
    assert elapsed < 2.0
