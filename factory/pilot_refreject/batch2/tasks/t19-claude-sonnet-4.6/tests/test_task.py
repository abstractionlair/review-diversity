from solution import TreeNode, zigzag_level_order


def make_tree(values: list) -> TreeNode | None:
    """Build a complete binary tree from a level-order list. None means missing node."""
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


def test_single_node_negative():
    root = TreeNode(-7)
    assert zigzag_level_order(root) == [[-7]]


# --- Direction tests ---

def test_three_levels_complete():
    # Level 0 L->R, Level 1 R->L, Level 2 L->R
    root = make_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5, 6, 7]]


def test_two_levels():
    # Root with two children
    root = make_tree([1, 2, 3])
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2]]


def test_four_levels():
    # Level 3 should be right-to-left
    root = make_tree([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15])
    result = zigzag_level_order(root)
    assert result[0] == [1]
    assert result[1] == [3, 2]
    assert result[2] == [4, 5, 6, 7]
    assert result[3] == [15, 14, 13, 12, 11, 10, 9, 8]


def test_level_1_right_to_left():
    # Specifically verify level 1 is reversed
    root = make_tree([10, 20, 30])
    result = zigzag_level_order(root)
    assert result[1] == [30, 20]


def test_level_2_left_to_right():
    # Level 2 must be left-to-right even though level 1 was right-to-left
    root = make_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    assert result[2] == [4, 5, 6, 7]


# --- Skewed trees ---

def test_left_skewed_tree():
    # 1 -> 2 -> 3 -> 4 (all left children)
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.left.left = TreeNode(3)
    root.left.left.left = TreeNode(4)
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_right_skewed_tree():
    # 1 -> 2 -> 3 -> 4 (all right children)
    root = TreeNode(1)
    root.right = TreeNode(2)
    root.right.right = TreeNode(3)
    root.right.right.right = TreeNode(4)
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


# --- Mixed / unbalanced trees ---

def test_unbalanced_tree():
    # Root=1, left=2 (with children 4,5), right=3 (no children)
    root = make_tree([1, 2, 3, 4, 5, None, None])
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5]]


def test_negative_values():
    root = make_tree([-1, -2, -3, -4, -5])
    result = zigzag_level_order(root)
    assert result[0] == [-1]
    assert result[1] == [-3, -2]
    assert result[2] == [-4, -5]


def test_duplicate_values():
    root = make_tree([5, 5, 5, 5, 5, 5, 5])
    result = zigzag_level_order(root)
    assert result == [[5], [5, 5], [5, 5, 5, 5]]


def test_does_not_modify_tree():
    root = make_tree([1, 2, 3, 4, 5, 6, 7])
    # Record original structure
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
