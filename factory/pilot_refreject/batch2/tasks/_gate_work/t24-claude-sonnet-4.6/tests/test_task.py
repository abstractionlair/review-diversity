from solution import TreeNode, zigzag_level_order


# ── helpers ──────────────────────────────────────────────────────────────────

def make_tree(values: list):
    """
    Build a binary tree from a level-order list.
    None entries represent missing nodes.
    """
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


# ── tests ─────────────────────────────────────────────────────────────────────

def test_empty_tree():
    """Empty tree returns empty list."""
    assert zigzag_level_order(None) == []


def test_single_node():
    """Single node returns one level with that value."""
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


def test_three_levels_complete():
    """Classic three-level complete tree, all zigzag directions correct."""
    root = make_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5, 6, 7]]


def test_two_levels_left_right():
    """Two-level tree: root left-to-right, children right-to-left."""
    root = make_tree([1, 2, 3])
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2]]


def test_level_0_is_left_to_right():
    """Level 0 (root) is always left-to-right (single element confirms direction)."""
    root = TreeNode(99)
    result = zigzag_level_order(root)
    assert result[0] == [99]


def test_level_1_is_right_to_left():
    """Level 1 children appear right-to-left."""
    root = make_tree([10, 20, 30])
    result = zigzag_level_order(root)
    assert result[1] == [30, 20]


def test_four_levels_alternation():
    """Four-level tree verifies alternation continues beyond level 2."""
    #        1
    #      /   \
    #     2     3
    #    / \   / \
    #   4   5 6   7
    #  /
    # 8
    root = make_tree([1, 2, 3, 4, 5, 6, 7, 8])
    result = zigzag_level_order(root)
    assert result[0] == [1]          # even: L→R
    assert result[1] == [3, 2]       # odd:  R→L
    assert result[2] == [4, 5, 6, 7] # even: L→R
    assert result[3] == [8]          # odd:  R→L (single element)


def test_left_skewed_tree():
    """Left-skewed tree: each level has one node, all single-element lists."""
    root = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4))))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_right_skewed_tree():
    """Right-skewed tree: each level has one node."""
    node = TreeNode(5)
    node.right = TreeNode(6)
    node.right.right = TreeNode(7)
    result = zigzag_level_order(node)
    assert result == [[5], [6], [7]]


def test_unbalanced_tree():
    """Unbalanced tree with varying node counts per level."""
    #      1
    #     /
    #    2
    #     \
    #      3
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.left.right = TreeNode(3)
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3]]


def test_duplicate_values():
    """Duplicate node values are preserved in zigzag order."""
    root = make_tree([5, 5, 5, 5, 5, 5, 5])
    result = zigzag_level_order(root)
    assert result == [[5], [5, 5], [5, 5, 5, 5]]


def test_negative_values():
    """Negative values are handled correctly."""
    root = make_tree([-1, -2, -3])
    result = zigzag_level_order(root)
    assert result == [[-1], [-3, -2]]


def test_does_not_modify_tree():
    """The function must not alter the structure or values of the input tree."""
    root = make_tree([1, 2, 3, 4, 5, 6, 7])
    # capture original structure
    original_vals = [
        root.val,
        root.left.val, root.right.val,
        root.left.left.val, root.left.right.val,
        root.right.left.val, root.right.right.val,
    ]
    zigzag_level_order(root)
    after_vals = [
        root.val,
        root.left.val, root.right.val,
        root.left.left.val, root.left.right.val,
        root.right.left.val, root.right.right.val,
    ]
    assert original_vals == after_vals


def test_large_complete_tree():
    """Five-level complete tree checks alternation at scale."""
    # levels: 0→L-R, 1→R-L, 2→L-R, 3→R-L, 4→L-R
    vals = list(range(1, 32))  # 31 nodes, 5 levels (0-indexed 0..4)
    root = make_tree(vals)
    result = zigzag_level_order(root)
    assert result[0] == [1]
    assert result[1] == [3, 2]
    assert result[2] == [4, 5, 6, 7]
    assert result[3] == [15, 14, 13, 12, 11, 10, 9, 8]
    assert result[4] == [16, 17, 18, 19, 20, 21, 22, 23,
                         24, 25, 26, 27, 28, 29, 30, 31]
