from solution import TreeNode, zigzag_level_order


# Helper to build a tree from a level-order list (None = missing node)
def build_tree(values: list) -> TreeNode | None:
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue = [root]
    i = 1
    while queue and i < len(values):
        node = queue.pop(0)
        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1
    return root


def test_empty_tree():
    """Empty tree returns empty list."""
    assert zigzag_level_order(None) == []


def test_single_node():
    """Single node tree returns one level with that value."""
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


def test_three_levels_complete():
    """Complete binary tree with 3 levels follows zigzag pattern."""
    root = build_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5, 6, 7]]


def test_two_levels_both_children():
    """Two-level tree: root left-to-right, children right-to-left."""
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2]]


def test_two_levels_left_child_only():
    """Root with only a left child: level 1 has one element."""
    root = TreeNode(1, TreeNode(2), None)
    result = zigzag_level_order(root)
    assert result == [[1], [2]]


def test_two_levels_right_child_only():
    """Root with only a right child: level 1 has one element."""
    root = TreeNode(1, None, TreeNode(3))
    result = zigzag_level_order(root)
    assert result == [[1], [3]]


def test_left_skewed_tree():
    """Left-skewed tree: each level has exactly one node."""
    root = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4))))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_right_skewed_tree():
    """Right-skewed tree: each level has exactly one node."""
    root = TreeNode(1)
    root.right = TreeNode(2)
    root.right.right = TreeNode(3)
    root.right.right.right = TreeNode(4)
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_four_levels():
    """Four-level tree: alternating direction at each level."""
    #         1
    #        / \
    #       2   3
    #      /   / \
    #     4   6   7
    #    / \
    #   8   9
    root = build_tree([1, 2, 3, 4, None, 6, 7, 8, 9])
    result = zigzag_level_order(root)
    # Level 0 (L→R): [1]
    # Level 1 (R→L): [3, 2]
    # Level 2 (L→R): [4, 6, 7]
    # Level 3 (R→L): [9, 8]
    assert result == [[1], [3, 2], [4, 6, 7], [9, 8]]


def test_duplicate_values():
    """Duplicate values appear in correct positional order."""
    root = TreeNode(5, TreeNode(5, TreeNode(5), TreeNode(5)), TreeNode(5))
    result = zigzag_level_order(root)
    # Level 0 (L→R): [5]
    # Level 1 (R→L): [5, 5]
    # Level 2 (L→R): [5, 5]
    assert result == [[5], [5, 5], [5, 5]]


def test_level_direction_level0_left_to_right():
    """Level 0 is always left-to-right (just the root)."""
    root = TreeNode(99)
    result = zigzag_level_order(root)
    assert result[0] == [99]


def test_level_direction_level1_right_to_left():
    """Level 1 values are reversed compared to natural left-to-right order."""
    root = TreeNode(1, TreeNode(10), TreeNode(20))
    result = zigzag_level_order(root)
    # Natural order would be [10, 20]; zigzag gives [20, 10]
    assert result[1] == [20, 10]


def test_level_direction_level2_left_to_right():
    """Level 2 values are in natural left-to-right order."""
    root = build_tree([1, 2, 3, 10, 20, 30, 40])
    result = zigzag_level_order(root)
    # Level 2: left-to-right → [10, 20, 30, 40]
    assert result[2] == [10, 20, 30, 40]


def test_unbalanced_tree_asymmetric():
    """Asymmetric tree: nodes missing on one side at various levels."""
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.left.right = TreeNode(4)
    root.left.right.left = TreeNode(8)
    result = zigzag_level_order(root)
    # Level 0 (L→R): [1]
    # Level 1 (R→L): [2]
    # Level 2 (L→R): [4]
    # Level 3 (R→L): [8]
    assert result == [[1], [2], [4], [8]]
