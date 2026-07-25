from solution import TreeNode, zigzag_level_order


def make_tree(values: list) -> TreeNode | None:
    """Build a binary tree from a level-order list, None means missing node."""
    if not values:
        return None
    root = TreeNode(values[0])
    queue = [root]
    i = 1
    while i < len(values):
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
    """Single node returns one level with that value."""
    root = TreeNode(5)
    assert zigzag_level_order(root) == [[5]]


def test_single_node_zero_value():
    """Node with value 0 is included, not treated as sentinel."""
    root = TreeNode(0)
    assert zigzag_level_order(root) == [[0]]


def test_example1():
    """Standard three-level tree from the task description."""
    root = make_tree([3, 9, 20, None, None, 15, 7])
    assert zigzag_level_order(root) == [[3], [20, 9], [15, 7]]


def test_example2():
    """Four-level tree from the task description."""
    root = make_tree([1, 2, 3, 4, 5, None, 6])
    assert zigzag_level_order(root) == [[1], [3, 2], [4, 5, 6]]


def test_left_skewed_tree():
    """Tree where every node only has a left child."""
    root = TreeNode(1, TreeNode(2, TreeNode(3)))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3]]


def test_right_skewed_tree():
    """Tree where every node only has a right child."""
    root = TreeNode(1, None, TreeNode(2, None, TreeNode(3)))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3]]


def test_four_levels():
    """Perfect binary tree with 4 levels checks alternating directions."""
    root = make_tree([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15])
    result = zigzag_level_order(root)
    # Level 0 (L->R): [1]
    # Level 1 (R->L): [3, 2]
    # Level 2 (L->R): [4, 5, 6, 7]
    # Level 3 (R->L): [15, 14, 13, 12, 11, 10, 9, 8]
    assert result[0] == [1]
    assert result[1] == [3, 2]
    assert result[2] == [4, 5, 6, 7]
    assert result[3] == [15, 14, 13, 12, 11, 10, 9, 8]


def test_tree_not_modified():
    """Traversal does not alter the tree structure."""
    root = make_tree([3, 9, 20, None, None, 15, 7])
    zigzag_level_order(root)
    # Verify structure unchanged
    assert root.val == 3
    assert root.left.val == 9
    assert root.right.val == 20
    assert root.right.left.val == 15
    assert root.right.right.val == 7
    assert root.left.left is None
    assert root.left.right is None


def test_each_level_list_is_independent():
    """Mutating one returned inner list does not affect others."""
    root = make_tree([3, 9, 20, None, None, 15, 7])
    result = zigzag_level_order(root)
    original_level0 = list(result[0])
    result[1].clear()
    assert result[0] == original_level0


def test_two_level_tree():
    """Two-level tree: root left-right, children right-left."""
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    assert zigzag_level_order(root) == [[1], [3, 2]]


def test_unbalanced_tree_with_leaf():
    """Unbalanced tree where one branch is deeper than another."""
    # Tree:
    #     1
    #    / \
    #   2   3
    #  /
    # 4
    root = TreeNode(1, TreeNode(2, TreeNode(4)), TreeNode(3))
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4]]


def test_nodes_with_zero_values_in_middle():
    """Zero-valued nodes in middle of tree are included properly."""
    root = make_tree([0, 0, 0])
    result = zigzag_level_order(root)
    # Level 0 (L->R): [0]
    # Level 1 (R->L): [0, 0]
    assert result == [[0], [0, 0]]
