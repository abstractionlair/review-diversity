from solution import TreeNode, zigzag_level_order


# Helper to build a tree from a level-order list (None = missing node)
def build_tree(values):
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


def test_three_node_tree():
    # Level 0 (L→R): [1], Level 1 (R→L): [3, 2]
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    assert zigzag_level_order(root) == [[1], [3, 2]]


def test_four_levels():
    # Perfect binary tree of depth 3
    #         1
    #       2   3
    #      4 5 6 7
    root = build_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    assert result == [
        [1],          # level 0: L→R
        [3, 2],       # level 1: R→L
        [4, 5, 6, 7], # level 2: L→R
    ]


def test_left_skewed_tree():
    # 1 -> 2 -> 3 -> 4 (all left children)
    root = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4))))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_right_skewed_tree():
    # 1 -> 2 -> 3 -> 4 (all right children)
    root = TreeNode(1, None, TreeNode(2, None, TreeNode(3, None, TreeNode(4))))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_unbalanced_tree():
    #       1
    #      2
    #     3  4
    root = TreeNode(1, TreeNode(2, TreeNode(3), TreeNode(4)), None)
    result = zigzag_level_order(root)
    assert result == [
        [1],      # level 0: L→R
        [2],      # level 1: R→L (only one node)
        [4, 3],   # level 2: R→L
    ]


def test_zigzag_alternation_five_levels():
    #           1
    #         2   3
    #        4 5 6 7
    #       8
    root = build_tree([1, 2, 3, 4, 5, 6, 7])
    root.left.left.left = TreeNode(8)
    result = zigzag_level_order(root)
    assert result == [
        [1],          # level 0: L→R
        [3, 2],       # level 1: R→L
        [4, 5, 6, 7], # level 2: L→R
        [8],          # level 3: R→L (only one node)
    ]


def test_duplicate_values():
    # Tree with duplicate values
    #      5
    #    5   5
    #   5 5 5 5
    root = build_tree([5, 5, 5, 5, 5, 5, 5])
    result = zigzag_level_order(root)
    assert result == [
        [5],
        [5, 5],
        [5, 5, 5, 5],
    ]


def test_level1_right_to_left_ordering():
    # Explicitly test that level 1 is reversed
    #      1
    #    2   3
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    result = zigzag_level_order(root)
    assert result[1] == [3, 2]  # right-to-left


def test_level2_left_to_right_ordering():
    # Explicitly test that level 2 is NOT reversed
    #        1
    #      2   3
    #     4 5 6 7
    root = build_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    assert result[2] == [4, 5, 6, 7]  # left-to-right


def test_does_not_modify_tree():
    # Verify the tree structure is unchanged after traversal
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    zigzag_level_order(root)
    assert root.val == 1
    assert root.left.val == 2
    assert root.right.val == 3
    assert root.left.left is None
    assert root.left.right is None
    assert root.right.left is None
    assert root.right.right is None


def test_right_heavy_unbalanced():
    #     1
    #      3
    #       7
    #        9
    root = TreeNode(1, None, TreeNode(3, None, TreeNode(7, None, TreeNode(9))))
    result = zigzag_level_order(root)
    assert result == [[1], [3], [7], [9]]
