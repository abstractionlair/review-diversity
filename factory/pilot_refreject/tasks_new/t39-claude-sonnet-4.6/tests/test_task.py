from solution import TreeNode, zigzag_level_order


def make_tree(values):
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


def test_empty_tree():
    assert zigzag_level_order(None) == []


def test_single_node():
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


def test_root_level_is_left_to_right():
    root = TreeNode(5)
    result = zigzag_level_order(root)
    assert result[0] == [5]


def test_level_one_is_right_to_left():
    # Root with two children: left=9, right=20
    root = TreeNode(3, TreeNode(9), TreeNode(20))
    result = zigzag_level_order(root)
    assert result == [[3], [20, 9]]


def test_three_levels_example():
    # Tree: 3 -> (9, 20) -> (None, None, 15, 7)
    root = make_tree([3, 9, 20, None, None, 15, 7])
    result = zigzag_level_order(root)
    assert result == [[3], [20, 9], [15, 7]]


def test_four_levels():
    # Build a complete binary tree of depth 3
    root = make_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    # Level 0: [1]         (L->R)
    # Level 1: [3, 2]      (R->L)
    # Level 2: [4, 5, 6, 7] (L->R)
    assert result == [[1], [3, 2], [4, 5, 6, 7]]


def test_left_skewed_tree():
    # 1 -> 2 -> 3 -> 4
    root = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4))))
    result = zigzag_level_order(root)
    # Level 0: [1]  L->R
    # Level 1: [2]  R->L (only one node, same)
    # Level 2: [3]  L->R
    # Level 3: [4]  R->L
    assert result == [[1], [2], [3], [4]]


def test_right_skewed_tree():
    root = TreeNode(1, None, TreeNode(2, None, TreeNode(3, None, TreeNode(4))))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_missing_left_child_at_odd_level():
    # Root with only right child
    root = TreeNode(1, None, TreeNode(9))
    result = zigzag_level_order(root)
    # Level 1 is R->L, but only one node
    assert result == [[1], [9]]


def test_missing_right_child_at_odd_level():
    # Root with only left child
    root = TreeNode(1, TreeNode(7), None)
    result = zigzag_level_order(root)
    assert result == [[1], [7]]


def test_example_two_from_spec():
    # Tree: 1 -> (2, 3) -> (4, 5, None, 6)
    root = make_tree([1, 2, 3, 4, 5, None, 6])
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5, 6]]


def test_duplicate_values():
    # All nodes have value 1
    root = make_tree([1, 1, 1, 1, 1, 1, 1])
    result = zigzag_level_order(root)
    assert result == [[1], [1, 1], [1, 1, 1, 1]]


def test_does_not_mutate_tree():
    root = TreeNode(3, TreeNode(9), TreeNode(20, TreeNode(15), TreeNode(7)))
    # Record structure before
    original_root_val = root.val
    original_left_val = root.left.val
    original_right_val = root.right.val
    zigzag_level_order(root)
    assert root.val == original_root_val
    assert root.left.val == original_left_val
    assert root.right.val == original_right_val


def test_five_levels_alternating():
    # Build a tree 5 levels deep (complete)
    vals = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]
    root = make_tree(vals)
    result = zigzag_level_order(root)
    # Level 0: [1]                        L->R
    # Level 1: [3, 2]                     R->L
    # Level 2: [4, 5, 6, 7]               L->R
    # Level 3: [15,14,13,12,11,10,9,8]    R->L
    assert result[0] == [1]
    assert result[1] == [3, 2]
    assert result[2] == [4, 5, 6, 7]
    assert result[3] == [15, 14, 13, 12, 11, 10, 9, 8]
