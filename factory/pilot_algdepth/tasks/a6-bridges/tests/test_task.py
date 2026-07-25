import time

import pytest

from solution import find_bridges


def test_empty_graph_has_no_bridges():
    assert find_bridges(0, []) == []


def test_isolated_vertices_have_no_bridges():
    assert find_bridges(5, []) == []


def test_single_edge_is_a_bridge():
    assert find_bridges(2, [(0, 1)]) == [(0, 1)]


def test_tree_edges_are_all_bridges():
    edges = [(0, 1), (1, 2), (1, 3), (3, 4), (3, 5)]
    assert find_bridges(6, edges) == [(0, 1), (1, 2), (1, 3), (3, 4), (3, 5)]


def test_simple_cycle_has_no_bridges():
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    assert find_bridges(4, edges) == []


def test_cycle_with_tail_reports_only_tail_edges():
    edges = [(0, 1), (1, 2), (2, 3), (3, 0), (1, 4), (4, 5)]
    assert find_bridges(6, edges) == [(1, 4), (4, 5)]


def test_disconnected_graph_components_are_handled_independently():
    edges = [
        (0, 1),
        (1, 2),
        (2, 0),
        (3, 4),
        (4, 5),
        (6, 7),
        (7, 6),
    ]
    assert find_bridges(8, edges) == [(3, 4), (4, 5)]


def test_parallel_edges_between_two_nodes_are_not_bridges():
    assert find_bridges(2, [(0, 1), (1, 0)]) == []


def test_parallel_edge_with_tail_keeps_only_tail_bridge():
    edges = [(0, 1), (1, 0), (1, 2)]
    assert find_bridges(3, edges) == [(1, 2)]


def test_self_loops_are_ignored_for_bridge_output():
    edges = [(0, 0), (0, 1), (1, 1), (1, 2), (2, 2)]
    assert find_bridges(3, edges) == [(0, 1), (1, 2)]


def test_invalid_input_raises_value_error():
    with pytest.raises(ValueError):
        find_bridges(-1, [])

    with pytest.raises(ValueError):
        find_bridges(3, [(0, 3)])

    with pytest.raises(ValueError):
        find_bridges(3, [(0, 1, 2)])


def test_chain_of_triangles_performance_and_correctness():
    triangle_count = 1500
    n = triangle_count * 3
    edges = []

    for k in range(triangle_count):
        a = 3 * k
        b = a + 1
        c = a + 2
        edges.extend([(a, b), (b, c), (c, a)])

    for k in range(triangle_count - 1):
        edges.append((3 * k + 2, 3 * k + 3))

    expected = [(3 * k + 2, 3 * k + 3) for k in range(triangle_count - 1)]

    start = time.perf_counter()
    result = find_bridges(n, edges)
    elapsed = time.perf_counter() - start

    assert result == expected
    assert elapsed < 2.0, f"find_bridges took {elapsed:.3f}s, expected under 2.0s"
