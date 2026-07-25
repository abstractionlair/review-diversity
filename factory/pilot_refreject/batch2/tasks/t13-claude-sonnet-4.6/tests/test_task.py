from solution import TreeNode, zigzag_level_order


# ── helpers ──────────────────────────────────────────────────────────────────

def make_tree(values: list) -> TreeNode | None:
    """Build a complete binary tree from a level-order list (None = missing node)."""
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
    """Single-node tree returns one level with that value."""
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


def test_two_levels():
    """Root (L→R) then children (R→L)."""
    root = TreeNode(3, TreeNode(9), TreeNode(20))
    assert zigzag_level_order(root) == [[3], [20, 9]]


def test_three_levels_example1():
    """Classic three-level example from the task."""
    root = TreeNode(3,
        TreeNode(9),
        TreeNode(20, TreeNode(15), TreeNode(7))
    )
    assert zigzag_level_order(root) == [[3], [20, 9], [15, 7]]


def test_three_levels_example2():
    """Three-level tree with asymmetric right child."""
    root = TreeNode(1,
        TreeNode(2, TreeNode(4), TreeNode(5)),
        TreeNode(3, None, TreeNode(6))
    )
    assert zigzag_level_order(root) == [[1], [3, 2], [4, 5, 6]]


def test_right_skewed_tree():
    """Right-skewed tree: each level has exactly one node."""
    root = TreeNode(1, None, TreeNode(2, None, TreeNode(3)))
    # Level 0: [1] (L→R), Level 1: [2] (R→L, but only one node), Level 2: [3] (L→R)
    assert zigzag_level_order(root) == [[1], [2], [3]]


def test_left_skewed_tree():
    """Left-skewed tree: each level has exactly one node."""
    root = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4))))
    # Levels: [1], [2], [3], [4]
    assert zigzag_level_order(root) == [[1], [2], [3], [4]]


def test_four_levels_alternation():
    """Four-level tree to verify the L→R / R→L / L→R / R→L pattern."""
    #         1
    #        / \
    #       2   3
    #      / \ / \
    #     4  5 6  7
    #    /
    #   8
    root = make_tree([1, 2, 3, 4, 5, 6, 7, 8])
    result = zigzag_level_order(root)
    assert result[0] == [1]           # level 0: L→R
    assert result[1] == [3, 2]        # level 1: R→L
    assert result[2] == [4, 5, 6, 7]  # level 2: L→R
    assert result[3] == [8]           # level 3: R→L (only one node)


def test_complete_four_level_tree():
    """Complete binary tree with 4 levels (15 nodes)."""
    root = make_tree([1, 2, 3, 4, 5, 6, 7,
                      8, 9, 10, 11, 12, 13, 14, 15])
    result = zigzag_level_order(root)
    assert result[0] == [1]
    assert result[1] == [3, 2]
    assert result[2] == [4, 5, 6, 7]
    assert result[3] == [15, 14, 13, 12, 11, 10, 9, 8]


def test_only_left_child():
    """Root with only a left child."""
    root = TreeNode(10, TreeNode(5))
    assert zigzag_level_order(root) == [[10], [5]]


def test_only_right_child():
    """Root with only a right child."""
    root = TreeNode(10, None, TreeNode(15))
    assert zigzag_level_order(root) == [[10], [15]]


def test_tree_not_modified():
    """The traversal must not alter the tree structure."""
    root = TreeNode(1, TreeNode(2, TreeNode(4), TreeNode(5)), TreeNode(3))
    # Capture structure before
    before = (root.val, root.left.val, root.right.val,
              root.left.left.val, root.left.right.val)
    zigzag_level_order(root)
    after = (root.val, root.left.val, root.right.val,
             root.left.left.val, root.left.right.val)
    assert before == after


def test_level0_is_always_left_to_right():
    """Level 0 must always be left-to-right (single element confirming direction logic)."""
    root = TreeNode(99)
    result = zigzag_level_order(root)
    assert result == [[99]]


def test_duplicate_values():
    """Duplicate values in the tree are preserved in order."""
    root = TreeNode(1, TreeNode(1, TreeNode(1), TreeNode(1)), TreeNode(1))
    result = zigzag_level_order(root)
    assert result[0] == [1]
    assert result[1] == [1, 1]   # R→L but all same, still two elements
    assert result[2] == [1, 1]   # L→R
