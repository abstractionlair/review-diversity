from solution import TreeNode, zigzag_level_order


def build_tree(values):
    """Build a complete binary tree from a list (BFS order, None = missing node)."""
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


# --- Edge cases ---

def test_empty_tree():
    assert zigzag_level_order(None) == []


def test_single_node():
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


# --- Basic structure tests ---

def test_two_levels():
    #     1
    #    / \
    #   2   3
    root = build_tree([1, 2, 3])
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2]]


def test_three_levels_example():
    #       1
    #      / \
    #     2   3
    #    / \   \
    #   4   5   6
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4), TreeNode(5)),
                    TreeNode(3, None, TreeNode(6)))
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5, 6]]


def test_four_levels():
    #           1
    #          / \
    #         2   3
    #        / \ / \
    #       4  5 6  7
    #      /
    #     8
    root = build_tree([1, 2, 3, 4, 5, 6, 7])
    root.left.left.left = TreeNode(8)
    result = zigzag_level_order(root)
    # Level 0: [1]         left-to-right
    # Level 1: [3, 2]      right-to-left
    # Level 2: [4, 5, 6, 7] left-to-right
    # Level 3: [8]         right-to-left (single node, same either way)
    assert result == [[1], [3, 2], [4, 5, 6, 7], [8]]


def test_level_direction_alternates():
    """Verify even levels are L->R and odd levels are R->L explicitly."""
    root = build_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    # Level 0 (even): left-to-right
    assert result[0] == [1]
    # Level 1 (odd): right-to-left
    assert result[1] == [3, 2]
    # Level 2 (even): left-to-right
    assert result[2] == [4, 5, 6, 7]


# --- Skewed trees ---

def test_left_skewed_tree():
    #   1
    #  /
    # 2
    #  \   (wait, purely left-skewed)
    # Build: 1 -> 2 -> 3 -> 4 (all left children)
    root = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4))))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_right_skewed_tree():
    # 1 -> 2 -> 3 -> 4 (all right children)
    root = TreeNode(1, None, TreeNode(2, None, TreeNode(3, None, TreeNode(4))))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


# --- Asymmetric / unbalanced trees ---

def test_unbalanced_tree_left_heavy():
    #       1
    #      / \
    #     2   3
    #    / \
    #   4   5
    root = build_tree([1, 2, 3, 4, 5])
    result = zigzag_level_order(root)
    # Level 0: [1]
    # Level 1: [3, 2]   right-to-left
    # Level 2: [4, 5]   left-to-right (only under node 2)
    assert result == [[1], [3, 2], [4, 5]]


def test_unbalanced_tree_right_heavy():
    #     1
    #    / \
    #   2   3
    #       / \
    #      6   7
    root = TreeNode(1,
                    TreeNode(2),
                    TreeNode(3, TreeNode(6), TreeNode(7)))
    result = zigzag_level_order(root)
    # Level 0: [1]
    # Level 1: [3, 2]   right-to-left
    # Level 2: [6, 7]   left-to-right
    assert result == [[1], [3, 2], [6, 7]]


# --- Return type ---

def test_return_type_is_list_of_lists():
    root = build_tree([1, 2, 3])
    result = zigzag_level_order(root)
    assert isinstance(result, list)
    for level in result:
        assert isinstance(level, list)


# --- No mutation ---

def test_does_not_mutate_tree():
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    original_left_val = root.left.val
    original_right_val = root.right.val
    zigzag_level_order(root)
    assert root.val == 1
    assert root.left.val == original_left_val
    assert root.right.val == original_right_val


# --- Larger zigzag verification ---

def test_five_levels_zigzag():
    #              1
    #           /     \
    #          2       3
    #         / \     / \
    #        4   5   6   7
    #       / \
    #      8   9
    #     /
    #    10
    root = build_tree([1, 2, 3, 4, 5, 6, 7])
    root.left.left.left = TreeNode(8)
    root.left.left.right = TreeNode(9)
    root.left.left.left.left = TreeNode(10)
    result = zigzag_level_order(root)
    # Level 0: [1]              L->R
    # Level 1: [3, 2]           R->L
    # Level 2: [4, 5, 6, 7]     L->R
    # Level 3: [9, 8]           R->L  (children of node4: 8 left, 9 right → reversed)
    # Level 4: [10]             L->R
    assert result[0] == [1]
    assert result[1] == [3, 2]
    assert result[2] == [4, 5, 6, 7]
    assert result[3] == [9, 8]
    assert result[4] == [10]
