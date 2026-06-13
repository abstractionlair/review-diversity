from solution import zigzag_level_order, TreeNode


def test_empty_tree():
    """Empty tree returns empty list."""
    assert zigzag_level_order(None) == []


def test_single_node():
    """Single node tree returns one level with that node."""
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


def test_three_levels_complete():
    """Complete 3-level tree with zigzag pattern."""
    #       1
    #      / \
    #     2   3
    #    /\   /\
    #   4  5 6  7
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4), TreeNode(5)),
                    TreeNode(3, TreeNode(6), TreeNode(7)))
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5, 6, 7]]


def test_two_levels():
    """Two-level tree: root left-to-right, children right-to-left."""
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2]]


def test_level_zero_is_left_to_right():
    """Root level (level 0) must always be left-to-right (single element)."""
    root = TreeNode(99)
    result = zigzag_level_order(root)
    assert result[0] == [99]


def test_level_one_is_right_to_left():
    """Level 1 must be right-to-left."""
    root = TreeNode(1, TreeNode(10), TreeNode(20))
    result = zigzag_level_order(root)
    # Level 1 right-to-left: [20, 10]
    assert result[1] == [20, 10]


def test_level_two_is_left_to_right():
    """Level 2 must be left-to-right."""
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4), TreeNode(5)),
                    TreeNode(3, TreeNode(6), TreeNode(7)))
    result = zigzag_level_order(root)
    # Level 2 left-to-right: [4, 5, 6, 7]
    assert result[2] == [4, 5, 6, 7]


def test_left_skewed_tree():
    """Left-skewed tree: each level has one node, direction alternates but doesn't matter."""
    root = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4))))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_right_skewed_tree():
    """Right-skewed tree: each level has one node."""
    root = TreeNode(1, None, TreeNode(2, None, TreeNode(3, None, TreeNode(4))))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_unbalanced_tree():
    """Unbalanced tree with missing children — only existing nodes appear."""
    #     1
    #    / \
    #   2   3
    #  /     \
    # 4       5
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4), None),
                    TreeNode(3, None, TreeNode(5)))
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5]]


def test_four_levels():
    """Four-level tree to verify alternation continues correctly."""
    #         1
    #        / \
    #       2   3
    #      /\
    #     4  5
    #    /
    #   6
    root = TreeNode(1,
                    TreeNode(2,
                             TreeNode(4, TreeNode(6), None),
                             TreeNode(5)),
                    TreeNode(3))
    result = zigzag_level_order(root)
    # Level 0: [1]           left-to-right
    # Level 1: [3, 2]        right-to-left
    # Level 2: [4, 5]        left-to-right (children of 2 in order; 3 has no children)
    # Level 3: [6]           right-to-left (only node)
    assert result == [[1], [3, 2], [4, 5], [6]]


def test_result_length_equals_tree_height():
    """Number of levels in result equals the height of the tree."""
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4), None),
                    TreeNode(3))
    result = zigzag_level_order(root)
    assert len(result) == 3


def test_only_left_children_two_levels():
    """Root with only a left child — level 1 has one element."""
    root = TreeNode(5, TreeNode(3), None)
    result = zigzag_level_order(root)
    assert result == [[5], [3]]


def test_only_right_children_two_levels():
    """Root with only a right child — level 1 has one element."""
    root = TreeNode(5, None, TreeNode(8))
    result = zigzag_level_order(root)
    assert result == [[5], [8]]
