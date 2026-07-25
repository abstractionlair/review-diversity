from solution import TreeNode, zigzag_level_order


def test_empty_tree():
    assert zigzag_level_order(None) == []


def test_single_node():
    root = TreeNode(1)
    assert zigzag_level_order(root) == [[1]]


def test_two_levels():
    # Root with two children
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2]]


def test_three_levels_example():
    #        1
    #       / \
    #      2   3
    #     / \   \
    #    4   5   6
    root = TreeNode(
        1,
        TreeNode(2, TreeNode(4), TreeNode(5)),
        TreeNode(3, None, TreeNode(6)),
    )
    assert zigzag_level_order(root) == [[1], [3, 2], [4, 5, 6]]


def test_four_levels_zigzag():
    #           1
    #          / \
    #         2   3
    #        /     \
    #       4       5
    #      /         \
    #     6           7
    root = TreeNode(
        1,
        TreeNode(2, TreeNode(4, TreeNode(6), None), None),
        TreeNode(3, None, TreeNode(5, None, TreeNode(7))),
    )
    result = zigzag_level_order(root)
    # Level 0 (even, L→R): [1]
    # Level 1 (odd, R→L): [3, 2]
    # Level 2 (even, L→R): [4, 5]
    # Level 3 (odd, R→L): [7, 6]
    assert result == [[1], [3, 2], [4, 5], [7, 6]]


def test_left_only_tree():
    # 1 -> 2 -> 3 (left spine)
    root = TreeNode(1, TreeNode(2, TreeNode(3), None), None)
    result = zigzag_level_order(root)
    # Level 0 (even, L→R): [1]
    # Level 1 (odd, R→L): [2]  (only one node, reversed is same)
    # Level 2 (even, L→R): [3]
    assert result == [[1], [2], [3]]


def test_right_only_tree():
    # 1 -> 2 -> 3 (right spine)
    root = TreeNode(1, None, TreeNode(2, None, TreeNode(3)))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3]]


def test_unbalanced_level_direction():
    #      1
    #     / \
    #    2   3
    #   /
    #  4
    root = TreeNode(1, TreeNode(2, TreeNode(4), None), TreeNode(3))
    result = zigzag_level_order(root)
    # Level 0 (even): [1]
    # Level 1 (odd): [3, 2]
    # Level 2 (even): [4]
    assert result == [[1], [3, 2], [4]]


def test_duplicate_values():
    #      5
    #     / \
    #    5   5
    #   / \
    #  5   5
    root = TreeNode(
        5,
        TreeNode(5, TreeNode(5), TreeNode(5)),
        TreeNode(5),
    )
    result = zigzag_level_order(root)
    # Level 0 (even): [5]
    # Level 1 (odd, R→L): [5, 5]
    # Level 2 (even, L→R): [5, 5]
    assert result == [[5], [5, 5], [5, 5]]


def test_negative_and_zero_values():
    #       0
    #      / \
    #    -1   -2
    root = TreeNode(0, TreeNode(-1), TreeNode(-2))
    result = zigzag_level_order(root)
    # Level 0 (even): [0]
    # Level 1 (odd, R→L): [-2, -1]
    assert result == [[0], [-2, -1]]


def test_level_direction_alternates_correctly():
    # Verify that a 5-level tree alternates correctly
    #            1
    #           / \
    #          2   3
    #         / \
    #        4   5
    #       /
    #      6
    #     /
    #    7
    root = TreeNode(
        1,
        TreeNode(
            2,
            TreeNode(4, TreeNode(6, TreeNode(7), None), None),
            TreeNode(5),
        ),
        TreeNode(3),
    )
    result = zigzag_level_order(root)
    # Level 0 (even, L→R): [1]
    # Level 1 (odd, R→L): [3, 2]
    # Level 2 (even, L→R): [4, 5]
    # Level 3 (odd, R→L): [6]
    # Level 4 (even, L→R): [7]
    assert result == [[1], [3, 2], [4, 5], [6], [7]]


def test_single_node_is_level_zero_left_to_right():
    # Level 0 is always left-to-right; single node should not be reversed
    root = TreeNode(42)
    result = zigzag_level_order(root)
    assert result == [[42]]


def test_wide_level_odd():
    # A root with four children at level 1 (odd → R→L)
    root = TreeNode(
        1,
        TreeNode(2, TreeNode(5), TreeNode(6)),
        TreeNode(3, TreeNode(7), TreeNode(8)),
    )
    result = zigzag_level_order(root)
    # Level 0 (even, L→R): [1]
    # Level 1 (odd, R→L): [3, 2]
    # Level 2 (even, L→R): [5, 6, 7, 8]
    assert result == [[1], [3, 2], [5, 6, 7, 8]]
