from solution import TreeNode, zigzag_level_order


# ── helpers ──────────────────────────────────────────────────────────────────

def make_tree(values: list) -> TreeNode | None:
    """Build a complete binary tree from a level-order list (None = missing)."""
    if not values or values[0] is None:
        return None
    nodes = [TreeNode(v) if v is not None else None for v in values]
    for i, node in enumerate(nodes):
        if node is None:
            continue
        left_idx = 2 * i + 1
        right_idx = 2 * i + 2
        if left_idx < len(nodes):
            node.left = nodes[left_idx]
        if right_idx < len(nodes):
            node.right = nodes[right_idx]
    return nodes[0]


# ── tests ─────────────────────────────────────────────────────────────────────

def test_empty_tree():
    """Empty tree returns empty list."""
    assert zigzag_level_order(None) == []


def test_single_node():
    """Single-node tree returns one level with that value."""
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


def test_example_three_levels():
    """Classic example: 3 → [9, 20] → [15, 7]."""
    root = TreeNode(3,
                    TreeNode(9),
                    TreeNode(20, TreeNode(15), TreeNode(7)))
    assert zigzag_level_order(root) == [[3], [20, 9], [15, 7]]


def test_complete_four_levels():
    """Complete binary tree with 4 levels."""
    #          1
    #        /   \
    #       2     3
    #      / \   / \
    #     4   5 6   7
    #    /
    #   8
    root = make_tree([1, 2, 3, 4, 5, 6, 7, 8])
    result = zigzag_level_order(root)
    assert result[0] == [1]          # L→R
    assert result[1] == [3, 2]       # R→L
    assert result[2] == [4, 5, 6, 7] # L→R
    assert result[3] == [8]          # R→L  (only one node, direction doesn't change value)


def test_left_only_chain():
    """Left-only chain: each level has one node."""
    root = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4))))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_right_only_chain():
    """Right-only chain: each level has one node."""
    root = TreeNode(10)
    root.right = TreeNode(20)
    root.right.right = TreeNode(30)
    result = zigzag_level_order(root)
    assert result == [[10], [20], [30]]


def test_two_levels_direction():
    """Two-level tree: root L→R, children R→L."""
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2]]


def test_unbalanced_tree():
    """Unbalanced tree — deeper on the left."""
    #       1
    #      / \
    #     2   3
    #    /
    #   4
    #  /
    # 5
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4, TreeNode(5))),
                    TreeNode(3))
    result = zigzag_level_order(root)
    assert result[0] == [1]
    assert result[1] == [3, 2]
    assert result[2] == [4]
    assert result[3] == [5]


def test_duplicate_values():
    """Duplicate values are preserved in output."""
    root = TreeNode(5, TreeNode(5), TreeNode(5))
    result = zigzag_level_order(root)
    assert result == [[5], [5, 5]]


def test_negative_values():
    """Negative integer values are handled correctly."""
    root = TreeNode(-1, TreeNode(-2), TreeNode(-3))
    result = zigzag_level_order(root)
    assert result == [[-1], [-3, -2]]


def test_mixed_positive_negative():
    """Mixed positive/negative values across levels."""
    root = TreeNode(0,
                    TreeNode(-10, TreeNode(-20), TreeNode(20)),
                    TreeNode(10))
    result = zigzag_level_order(root)
    assert result[0] == [0]
    assert result[1] == [10, -10]
    assert result[2] == [-20, 20]


def test_result_is_list_of_lists():
    """Return type is always a list of lists, never None."""
    result = zigzag_level_order(None)
    assert isinstance(result, list)
    root = TreeNode(1)
    result2 = zigzag_level_order(root)
    assert isinstance(result2, list)
    assert all(isinstance(level, list) for level in result2)


def test_five_level_zigzag():
    """Five-level complete tree — verify every level direction."""
    root = make_tree([1, 2, 3, 4, 5, 6, 7,
                      8, 9, 10, 11, 12, 13, 14, 15])
    result = zigzag_level_order(root)
    assert result[0] == [1]                         # L→R
    assert result[1] == [3, 2]                      # R→L
    assert result[2] == [4, 5, 6, 7]               # L→R
    assert result[3] == [15, 14, 13, 12, 11, 10, 9, 8]  # R→L
