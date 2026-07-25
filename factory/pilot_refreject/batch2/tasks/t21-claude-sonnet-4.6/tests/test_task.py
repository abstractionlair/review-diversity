from solution import TreeNode, zigzag_level_order


def test_empty_tree():
    assert zigzag_level_order(None) == []


def test_single_node():
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


def test_single_node_zero():
    root = TreeNode(0)
    assert zigzag_level_order(root) == [[0]]


def test_two_levels():
    # Level 0 (L→R): [1]
    # Level 1 (R→L): [3, 2]
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    assert zigzag_level_order(root) == [[1], [3, 2]]


def test_three_levels_complete():
    #         1
    #        / \
    #       2   3
    #      / \ / \
    #     4  5 6  7
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4), TreeNode(5)),
                    TreeNode(3, TreeNode(6), TreeNode(7)))
    assert zigzag_level_order(root) == [[1], [3, 2], [4, 5, 6, 7]]


def test_four_levels():
    #           1
    #          / \
    #         2   3
    #        /     \
    #       4       5
    #      /         \
    #     6           7
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4, TreeNode(6), None), None),
                    TreeNode(3, None, TreeNode(5, None, TreeNode(7))))
    # Level 0 (L→R): [1]
    # Level 1 (R→L): [3, 2]
    # Level 2 (L→R): [4, 5]
    # Level 3 (R→L): [7, 6]
    assert zigzag_level_order(root) == [[1], [3, 2], [4, 5], [7, 6]]


def test_left_skewed_tree():
    # All nodes are left children
    root = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4))))
    # Level 0 (L→R): [1]
    # Level 1 (R→L): [2]
    # Level 2 (L→R): [3]
    # Level 3 (R→L): [4]
    assert zigzag_level_order(root) == [[1], [2], [3], [4]]


def test_right_skewed_tree():
    root = TreeNode(10, None, TreeNode(20, None, TreeNode(30)))
    # Level 0 (L→R): [10]
    # Level 1 (R→L): [20]
    # Level 2 (L→R): [30]
    assert zigzag_level_order(root) == [[10], [20], [30]]


def test_negative_values():
    root = TreeNode(-1, TreeNode(-2), TreeNode(-3))
    # Level 0 (L→R): [-1]
    # Level 1 (R→L): [-3, -2]
    assert zigzag_level_order(root) == [[-1], [-3, -2]]


def test_mixed_positive_negative():
    root = TreeNode(0,
                    TreeNode(-5, TreeNode(3), TreeNode(-1)),
                    TreeNode(5))
    # Level 0 (L→R): [0]
    # Level 1 (R→L): [5, -5]
    # Level 2 (L→R): [3, -1]
    assert zigzag_level_order(root) == [[0], [5, -5], [3, -1]]


def test_no_mutation_of_tree():
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    original_left_val = root.left.val
    original_right_val = root.right.val
    zigzag_level_order(root)
    assert root.val == 1
    assert root.left.val == original_left_val
    assert root.right.val == original_right_val
    assert root.left.left is None
    assert root.right.right is None


def test_return_type_is_list_of_lists():
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    result = zigzag_level_order(root)
    assert isinstance(result, list)
    for level in result:
        assert isinstance(level, list)
        for val in level:
            assert isinstance(val, int)


def test_unbalanced_right_heavy():
    #      1
    #     / \
    #    2   3
    #       / \
    #      6   7
    root = TreeNode(1,
                    TreeNode(2),
                    TreeNode(3, TreeNode(6), TreeNode(7)))
    # Level 0 (L→R): [1]
    # Level 1 (R→L): [3, 2]
    # Level 2 (L→R): [6, 7]
    assert zigzag_level_order(root) == [[1], [3, 2], [6, 7]]
