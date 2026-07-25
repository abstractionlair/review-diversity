from solution import TreeNode, zigzag_level_order


# ── helpers ──────────────────────────────────────────────────────────────────

def make_tree(values: list):
    """Build a complete binary tree from a level-order list (None = missing node)."""
    if not values or values[0] is None:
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


# ── edge cases ────────────────────────────────────────────────────────────────

def test_empty_tree():
    """None root returns empty list."""
    assert zigzag_level_order(None) == []


def test_single_node():
    """Single node returns [[val]]."""
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


def test_single_node_negative_value():
    """Single node with a negative value."""
    root = TreeNode(-5)
    assert zigzag_level_order(root) == [[-5]]


# ── two-level trees ───────────────────────────────────────────────────────────

def test_two_levels_complete():
    """Root + two children: level 1 is reversed."""
    root = make_tree([1, 2, 3])
    assert zigzag_level_order(root) == [[1], [3, 2]]


def test_two_levels_left_child_only():
    """Root with only a left child."""
    root = TreeNode(1, left=TreeNode(2))
    assert zigzag_level_order(root) == [[1], [2]]


def test_two_levels_right_child_only():
    """Root with only a right child."""
    root = TreeNode(1, right=TreeNode(3))
    assert zigzag_level_order(root) == [[1], [3]]


# ── three-level trees ─────────────────────────────────────────────────────────

def test_three_levels_complete():
    """Classic 3-level complete binary tree."""
    root = make_tree([1, 2, 3, 4, 5, 6, 7])
    assert zigzag_level_order(root) == [[1], [3, 2], [4, 5, 6, 7]]


def test_three_levels_partial():
    """Three levels where some children are missing."""
    #       1
    #      / \
    #     2   3
    #    /     \
    #   4       7
    root = make_tree([1, 2, 3, 4, None, None, 7])
    assert zigzag_level_order(root) == [[1], [3, 2], [4, 7]]


# ── deeper / skewed trees ─────────────────────────────────────────────────────

def test_left_skewed_tree():
    """All nodes are left children — one node per level."""
    root = TreeNode(1, left=TreeNode(2, left=TreeNode(3)))
    assert zigzag_level_order(root) == [[1], [2], [3]]


def test_right_skewed_tree():
    """All nodes are right children — one node per level."""
    root = TreeNode(1, right=TreeNode(2, right=TreeNode(3, right=TreeNode(4))))
    assert zigzag_level_order(root) == [[1], [2], [3], [4]]


def test_four_levels_zigzag_direction():
    """Four-level complete tree — verify all four zigzag directions."""
    root = make_tree([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15])
    result = zigzag_level_order(root)
    assert result[0] == [1]                        # left-to-right
    assert result[1] == [3, 2]                     # right-to-left
    assert result[2] == [4, 5, 6, 7]               # left-to-right
    assert result[3] == [15, 14, 13, 12, 11, 10, 9, 8]  # right-to-left


def test_zero_values():
    """Node values of zero are handled correctly."""
    root = make_tree([0, 0, 0])
    assert zigzag_level_order(root) == [[0], [0, 0]]


def test_does_not_mutate_tree():
    """The function must not change the tree structure."""
    root = make_tree([1, 2, 3, 4, 5, 6, 7])
    # Capture original structure before call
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
