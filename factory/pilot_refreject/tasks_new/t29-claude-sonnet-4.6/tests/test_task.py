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


def test_two_levels_left_to_right_then_right_to_left():
    """Root (level 0) left-to-right; level 1 right-to-left."""
    root = build_tree([1, 2, 3])
    assert zigzag_level_order(root) == [[1], [3, 2]]


def test_three_levels_alternating():
    """Three-level complete tree with correct zigzag."""
    root = build_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5, 6, 7]]


def test_example_from_spec():
    """Exact example given in the task description."""
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.right = TreeNode(3)
    root.left.left = TreeNode(4)
    root.left.right = TreeNode(5)
    root.right.right = TreeNode(6)
    assert zigzag_level_order(root) == [[1], [3, 2], [4, 5, 6]]


def test_four_levels():
    """Four levels: even levels L→R, odd levels R→L."""
    root = build_tree([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15])
    result = zigzag_level_order(root)
    assert result[0] == [1]                        # level 0: L→R
    assert result[1] == [3, 2]                     # level 1: R→L
    assert result[2] == [4, 5, 6, 7]               # level 2: L→R
    assert result[3] == [15, 14, 13, 12, 11, 10, 9, 8]  # level 3: R→L


def test_left_skewed_tree():
    """Left-skewed tree: each level has one node, direction still alternates."""
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.left.left = TreeNode(3)
    root.left.left.left = TreeNode(4)
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_right_skewed_tree():
    """Right-skewed tree: each level has one node, direction still alternates."""
    root = TreeNode(10)
    root.right = TreeNode(20)
    root.right.right = TreeNode(30)
    result = zigzag_level_order(root)
    assert result == [[10], [20], [30]]


def test_number_of_levels_equals_tree_height():
    """Output length must equal tree height."""
    root = build_tree([1, 2, 3, 4, 5, None, None])
    result = zigzag_level_order(root)
    assert len(result) == 3


def test_mixed_tree_partial_children():
    """Mixed tree where some nodes have one child and some have two."""
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.right = TreeNode(3)
    root.left.right = TreeNode(4)
    root.right.left = TreeNode(5)
    root.right.right = TreeNode(6)
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5, 6]]


def test_level_order_values_are_correct_not_just_reversed():
    """Ensure right-to-left levels are truly reversed, not shuffled."""
    root = build_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    # Level 1 should be exactly [3, 2], not [2, 3]
    assert result[1] == [3, 2]
    # Level 2 should be exactly [4, 5, 6, 7] (left-to-right)
    assert result[2] == [4, 5, 6, 7]


def test_negative_and_zero_values():
    """Tree nodes may have negative or zero values."""
    root = TreeNode(0)
    root.left = TreeNode(-1)
    root.right = TreeNode(-2)
    root.left.left = TreeNode(-3)
    result = zigzag_level_order(root)
    assert result == [[0], [-2, -1], [-3]]
