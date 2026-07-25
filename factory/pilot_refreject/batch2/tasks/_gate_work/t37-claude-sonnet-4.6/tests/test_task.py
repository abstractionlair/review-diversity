from solution import zigzag_level_order, TreeNode


def make_tree(values: list) -> TreeNode | None:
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


# ── Edge cases ────────────────────────────────────────────────────────────────

def test_empty_tree():
    assert zigzag_level_order(None) == []


def test_single_node():
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


# ── Direction correctness ─────────────────────────────────────────────────────

def test_two_levels_direction():
    # Level 0: [1] (L→R), Level 1: [3, 2] (R→L)
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    assert zigzag_level_order(root) == [[1], [3, 2]]


def test_three_levels_direction():
    #        1
    #       / \
    #      2   3
    #     / \   \
    #    4   5   6
    root = make_tree([1, 2, 3, 4, 5, None, 6])
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5, 6]]


def test_four_levels_direction():
    #          1
    #         / \
    #        2   3
    #       / \ / \
    #      4  5 6  7
    #     /
    #    8
    root = make_tree([1, 2, 3, 4, 5, 6, 7])
    root.left.left.left = TreeNode(8)
    result = zigzag_level_order(root)
    # Level 0 (L→R): [1]
    # Level 1 (R→L): [3, 2]
    # Level 2 (L→R): [4, 5, 6, 7]
    # Level 3 (R→L): [8]
    assert result == [[1], [3, 2], [4, 5, 6, 7], [8]]


def test_level_2_is_left_to_right():
    # Ensure level 2 is NOT reversed (even level)
    root = make_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    assert result[2] == [4, 5, 6, 7]


def test_level_1_reversal_order():
    # At level 1, children appear R→L relative to their left-to-right BFS order
    root = TreeNode(10, TreeNode(20), TreeNode(30))
    result = zigzag_level_order(root)
    assert result[1] == [30, 20]


# ── Unbalanced / skewed trees ─────────────────────────────────────────────────

def test_right_skewed_tree():
    # 1 -> 2 -> 3 -> 4 (all right children)
    root = TreeNode(1)
    root.right = TreeNode(2)
    root.right.right = TreeNode(3)
    root.right.right.right = TreeNode(4)
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_left_skewed_tree():
    # 1 -> 2 -> 3 (all left children)
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.left.left = TreeNode(3)
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3]]


def test_unbalanced_missing_right():
    #      1
    #     /
    #    2
    #   / \
    #  3   4
    root = TreeNode(1, TreeNode(2, TreeNode(3), TreeNode(4)))
    result = zigzag_level_order(root)
    # Level 0 (L→R): [1]
    # Level 1 (R→L): [2]
    # Level 2 (L→R): [3, 4]
    assert result == [[1], [2], [3, 4]]


# ── Value correctness ─────────────────────────────────────────────────────────

def test_all_values_present():
    root = make_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    all_vals = [v for level in result for v in level]
    assert sorted(all_vals) == [1, 2, 3, 4, 5, 6, 7]


def test_number_of_levels():
    root = make_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    assert len(result) == 3


def test_duplicate_values():
    # Duplicates should all appear; positions matter
    root = TreeNode(5, TreeNode(5), TreeNode(5))
    result = zigzag_level_order(root)
    assert result == [[5], [5, 5]]
