from solution import TreeNode, zigzag_level_order


def test_empty_tree():
    assert zigzag_level_order(None) == []


def test_single_node():
    root = TreeNode(1)
    assert zigzag_level_order(root) == [[1]]


def test_three_levels_complete():
    # Tree:
    #       1
    #      / \
    #     2   3
    #    / \ / \
    #   4  5 6  7
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4), TreeNode(5)),
                    TreeNode(3, TreeNode(6), TreeNode(7)))
    assert zigzag_level_order(root) == [[1], [3, 2], [4, 5, 6, 7]]


def test_two_levels():
    # Tree:
    #     1
    #    / \
    #   2   3
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    assert zigzag_level_order(root) == [[1], [3, 2]]


def test_level_zero_is_left_to_right():
    # Root level should always be left-to-right (single element, but direction is even)
    root = TreeNode(42)
    result = zigzag_level_order(root)
    assert result[0] == [42]


def test_level_one_is_right_to_left():
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    result = zigzag_level_order(root)
    # Level 1 should be right-to-left: [3, 2]
    assert result[1] == [3, 2]


def test_level_two_is_left_to_right():
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4), TreeNode(5)),
                    TreeNode(3, TreeNode(6), TreeNode(7)))
    result = zigzag_level_order(root)
    # Level 2 should be left-to-right: [4, 5, 6, 7]
    assert result[2] == [4, 5, 6, 7]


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
    # Tree:
    #     1
    #    / \
    #   2   3
    #      / \
    #     4   5
    root = TreeNode(1,
                    TreeNode(2),
                    TreeNode(3, TreeNode(4), TreeNode(5)))
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5]]


def test_duplicate_values():
    # Tree with duplicate values
    #      5
    #     / \
    #    5   5
    #   /     \
    #  5       5
    root = TreeNode(5,
                    TreeNode(5, TreeNode(5), None),
                    TreeNode(5, None, TreeNode(5)))
    result = zigzag_level_order(root)
    assert result == [[5], [5, 5], [5, 5]]


def test_four_levels():
    # Tree:
    #           1
    #          / \
    #         2   3
    #        / \
    #       4   5
    #      /
    #     6
    root = TreeNode(1,
                    TreeNode(2,
                             TreeNode(4, TreeNode(6), None),
                             TreeNode(5)),
                    TreeNode(3))
    result = zigzag_level_order(root)
    # Level 0: [1]          (left-to-right)
    # Level 1: [3, 2]       (right-to-left)
    # Level 2: [4, 5]       (left-to-right)
    # Level 3: [6]          (right-to-left, only one node)
    assert result == [[1], [3, 2], [4, 5], [6]]


def test_only_left_child():
    root = TreeNode(1, TreeNode(2), None)
    result = zigzag_level_order(root)
    # Level 1 is right-to-left, but only has [2]
    assert result == [[1], [2]]


def test_only_right_child():
    root = TreeNode(1, None, TreeNode(3))
    result = zigzag_level_order(root)
    # Level 1 is right-to-left, but only has [3]
    assert result == [[1], [3]]
