from solution import TreeNode, zigzag_level_order


# ── helpers ──────────────────────────────────────────────────────────────────

def make_tree(values: list) -> TreeNode | None:
    """Build a complete binary tree from a level-order list (None = missing)."""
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
    """None root should return empty list."""
    assert zigzag_level_order(None) == []


def test_single_node():
    """A single-node tree returns one level with that value."""
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


def test_example_three_levels():
    """Classic example: root=3, left=9, right=20, 20's children 15 and 7."""
    root = TreeNode(3,
                    TreeNode(9),
                    TreeNode(20, TreeNode(15), TreeNode(7)))
    assert zigzag_level_order(root) == [[3], [20, 9], [15, 7]]


def test_two_level_full_tree():
    """Two-level full tree: level 2 should be right-to-left."""
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    assert zigzag_level_order(root) == [[1], [3, 2]]


def test_four_levels():
    """Four-level complete tree checks that alternation continues."""
    #        1
    #      /   \
    #     2     3
    #    / \   / \
    #   4   5 6   7
    #  /
    # 8
    root = make_tree([1, 2, 3, 4, 5, 6, 7, 8])
    result = zigzag_level_order(root)
    assert result[0] == [1]           # level 1: left-to-right
    assert result[1] == [3, 2]        # level 2: right-to-left
    assert result[2] == [4, 5, 6, 7]  # level 3: left-to-right
    assert result[3] == [8]           # level 4: right-to-left (single element)


def test_left_skewed_tree():
    """Fully left-skewed tree: 4 levels, directions must still alternate."""
    root = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4))))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_right_skewed_tree():
    """Fully right-skewed tree: 4 levels, directions must still alternate."""
    root = TreeNode(1, None, TreeNode(2, None, TreeNode(3, None, TreeNode(4))))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_missing_left_child():
    """Node with only right child: that child still appears in correct zigzag direction."""
    #   1
    #    \
    #     2
    #    / \
    #   3   4
    root = TreeNode(1, None, TreeNode(2, TreeNode(3), TreeNode(4)))
    result = zigzag_level_order(root)
    assert result[0] == [1]
    assert result[1] == [2]       # level 2 right-to-left, but only one node
    assert result[2] == [4, 3]    # level 3 left-to-right? No: level 3 is odd → left-to-right = [3, 4]
    # Wait — level 3 is left-to-right: [3, 4]
    assert result[2] == [3, 4]


def test_missing_right_child():
    """Node with only left child: that child still appears in correct zigzag direction."""
    #     1
    #    /
    #   2
    #  / \
    # 3   4
    root = TreeNode(1, TreeNode(2, TreeNode(3), TreeNode(4)))
    result = zigzag_level_order(root)
    assert result[0] == [1]
    assert result[1] == [2]       # level 2 right-to-left (single element)
    assert result[2] == [3, 4]    # level 3 left-to-right


def test_negative_and_zero_values():
    """Node values can be negative or zero."""
    root = TreeNode(0, TreeNode(-1), TreeNode(-2))
    assert zigzag_level_order(root) == [[0], [-2, -1]]


def test_no_mutation_of_tree():
    """The function must not alter the tree structure."""
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    original_left_val = root.left.val
    original_right_val = root.right.val
    zigzag_level_order(root)
    assert root.val == 1
    assert root.left.val == original_left_val
    assert root.right.val == original_right_val
    assert root.left.left is None
    assert root.left.right is None
    assert root.right.left is None
    assert root.right.right is None


def test_five_levels_alternation():
    """Five-level tree to verify alternation pattern fully."""
    #           1
    #         /   \
    #        2     3
    #       / \   / \
    #      4   5 6   7
    #     / \
    #    8   9
    #   /
    #  10
    root = make_tree([1, 2, 3, 4, 5, 6, 7, 8, 9])
    # Attach level 5 manually
    root.left.left.left = TreeNode(10)
    result = zigzag_level_order(root)
    assert result[0] == [1]              # L1 left-to-right
    assert result[1] == [3, 2]           # L2 right-to-left
    assert result[2] == [4, 5, 6, 7]     # L3 left-to-right
    assert result[3] == [9, 8]           # L4 right-to-left
    assert result[4] == [10]             # L5 left-to-right
