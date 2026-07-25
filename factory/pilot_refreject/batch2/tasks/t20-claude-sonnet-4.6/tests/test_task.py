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
    root = TreeNode(5)
    assert zigzag_level_order(root) == [[5]]


def test_perfect_three_levels():
    # Tree:       1
    #            / \
    #           2   3
    #          / \ / \
    #         4  5 6  7
    root = build_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5, 6, 7]]


def test_level_zero_always_left_to_right():
    root = TreeNode(42)
    result = zigzag_level_order(root)
    assert result[0] == [42]


def test_level_one_right_to_left():
    # Tree:   1
    #        / \
    #       2   3
    root = build_tree([1, 2, 3])
    result = zigzag_level_order(root)
    assert result[1] == [3, 2]


def test_level_two_left_to_right():
    # Tree:       1
    #            / \
    #           2   3
    #          / \ / \
    #         4  5 6  7
    root = build_tree([1, 2, 3, 4, 5, 6, 7])
    result = zigzag_level_order(root)
    assert result[2] == [4, 5, 6, 7]


def test_four_levels_zigzag():
    # Perfect binary tree with 4 levels (depth 3)
    root = build_tree([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15])
    result = zigzag_level_order(root)
    assert result[0] == [1]
    assert result[1] == [3, 2]
    assert result[2] == [4, 5, 6, 7]
    assert result[3] == [15, 14, 13, 12, 11, 10, 9, 8]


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


def test_missing_left_child():
    # Tree:   1
    #          \
    #           3
    root = TreeNode(1, None, TreeNode(3))
    result = zigzag_level_order(root)
    assert result == [[1], [3]]


def test_missing_right_child():
    # Tree:   1
    #        /
    #       2
    root = TreeNode(1, TreeNode(2), None)
    result = zigzag_level_order(root)
    assert result == [[1], [2]]


def test_unbalanced_tree():
    # Tree:   1
    #        / \
    #       2   3
    #      /
    #     4
    #    /
    #   5
    root = build_tree([1, 2, 3, 4, None])
    root.left.left.left = TreeNode(5)
    result = zigzag_level_order(root)
    assert result[0] == [1]
    assert result[1] == [3, 2]
    assert result[2] == [4]
    assert result[3] == [5]


def test_return_type_is_list_of_lists():
    root = TreeNode(1)
    result = zigzag_level_order(root)
    assert isinstance(result, list)
    assert all(isinstance(level, list) for level in result)


def test_tree_not_modified():
    root = build_tree([1, 2, 3, 4, 5, 6, 7])
    # Record structure before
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
