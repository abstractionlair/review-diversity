from solution import TreeNode, zigzag_level_order


# Helper to build a tree from a list (BFS order, None = missing node)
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


def test_three_levels_complete():
    # Level 1 (L->R): [1]
    # Level 2 (R->L): [3, 2]
    # Level 3 (L->R): [4, 5, 6, 7]
    root = build_tree([1, 2, 3, 4, 5, 6, 7])
    assert zigzag_level_order(root) == [[1], [3, 2], [4, 5, 6, 7]]


def test_two_levels():
    # Level 1 (L->R): [1]
    # Level 2 (R->L): [3, 2]
    root = build_tree([1, 2, 3])
    assert zigzag_level_order(root) == [[1], [3, 2]]


def test_level_1_is_left_to_right():
    # Root level must always be left-to-right (single element, but direction is L->R)
    root = TreeNode(99)
    result = zigzag_level_order(root)
    assert result[0] == [99]


def test_level_2_is_right_to_left():
    # Level 2 should be right-to-left
    root = build_tree([1, 2, 3])
    result = zigzag_level_order(root)
    assert result[1] == [3, 2]


def test_level_3_is_left_to_right():
    root = build_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    assert result[2] == [4, 5, 6, 7]


def test_left_skewed_tree():
    # 1 -> 2 -> 3 -> 4 (all left children)
    root = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4))))
    result = zigzag_level_order(root)
    # Level 1 (L->R): [1]
    # Level 2 (R->L): [2]
    # Level 3 (L->R): [3]
    # Level 4 (R->L): [4]
    assert result == [[1], [2], [3], [4]]


def test_right_skewed_tree():
    # 1 -> 2 -> 3 -> 4 (all right children)
    root = TreeNode(1, None, TreeNode(2, None, TreeNode(3, None, TreeNode(4))))
    result = zigzag_level_order(root)
    # Level 1 (L->R): [1]
    # Level 2 (R->L): [2]
    # Level 3 (L->R): [3]
    # Level 4 (R->L): [4]
    assert result == [[1], [2], [3], [4]]


def test_unbalanced_tree():
    # Tree:
    #       1
    #      / \
    #     2   3
    #    /
    #   4
    #  /
    # 5
    root = build_tree([1, 2, 3, 4, None])
    root.left.left.left = TreeNode(5)
    result = zigzag_level_order(root)
    # Level 1 (L->R): [1]
    # Level 2 (R->L): [3, 2]
    # Level 3 (L->R): [4]
    # Level 4 (R->L): [5]
    assert result == [[1], [3, 2], [4], [5]]


def test_negative_values():
    root = build_tree([-1, -2, -3])
    result = zigzag_level_order(root)
    assert result == [[-1], [-3, -2]]


def test_zero_values():
    root = build_tree([0, 0, 0, 0, 0])
    result = zigzag_level_order(root)
    # Level 1 (L->R): [0]
    # Level 2 (R->L): [0, 0]
    # Level 3 (L->R): [0, 0]
    assert result == [[0], [0, 0], [0, 0]]


def test_four_levels():
    # 15-node complete tree
    root = build_tree([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15])
    result = zigzag_level_order(root)
    assert result[0] == [1]
    assert result[1] == [3, 2]
    assert result[2] == [4, 5, 6, 7]
    assert result[3] == [15, 14, 13, 12, 11, 10, 9, 8]


def test_only_right_child_at_root():
    root = TreeNode(1, None, TreeNode(2))
    result = zigzag_level_order(root)
    # Level 1 (L->R): [1]
    # Level 2 (R->L): [2]  (only one node, direction doesn't change the value)
    assert result == [[1], [2]]
