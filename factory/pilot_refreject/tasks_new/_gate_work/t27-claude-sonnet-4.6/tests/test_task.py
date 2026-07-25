from solution import TreeNode, zigzag_level_order


def test_empty_tree():
    assert zigzag_level_order(None) == []


def test_single_node():
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


def test_two_levels_left_to_right_then_right_to_left():
    # Level 0: [1], Level 1 (right-to-left): [3, 2]
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    assert zigzag_level_order(root) == [[1], [3, 2]]


def test_three_levels_classic_example():
    # Tree:
    #       3
    #      / \
    #     9   20
    #        /  \
    #       15    7
    root = TreeNode(3,
                    TreeNode(9),
                    TreeNode(20, TreeNode(15), TreeNode(7)))
    assert zigzag_level_order(root) == [[3], [20, 9], [15, 7]]


def test_four_levels_alternating():
    # Level 0 L->R: [1]
    # Level 1 R->L: [3, 2]
    # Level 2 L->R: [4, 5, 6, 7]
    # Level 3 R->L: [15, 14, 13, 12, 11, 10, 9, 8]
    n4 = TreeNode(4, TreeNode(8), TreeNode(9))
    n5 = TreeNode(5, TreeNode(10), TreeNode(11))
    n6 = TreeNode(6, TreeNode(12), TreeNode(13))
    n7 = TreeNode(7, TreeNode(14), TreeNode(15))
    n2 = TreeNode(2, n4, n5)
    n3 = TreeNode(3, n6, n7)
    root = TreeNode(1, n2, n3)
    assert zigzag_level_order(root) == [
        [1],
        [3, 2],
        [4, 5, 6, 7],
        [15, 14, 13, 12, 11, 10, 9, 8],
    ]


def test_left_skewed_tree():
    # Every node only has a left child
    # Level 0: [1], Level 1 R->L: [2], Level 2 L->R: [3], Level 3 R->L: [4]
    root = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4))))
    assert zigzag_level_order(root) == [[1], [2], [3], [4]]


def test_right_skewed_tree():
    # Every node only has a right child
    root = TreeNode(1)
    root.right = TreeNode(2)
    root.right.right = TreeNode(3)
    root.right.right.right = TreeNode(4)
    assert zigzag_level_order(root) == [[1], [2], [3], [4]]


def test_only_left_children_at_one_level():
    # Root has two children, but only the left child of the left subtree exists
    #       1
    #      / \
    #     2   3
    #    /
    #   4
    root = TreeNode(1, TreeNode(2, TreeNode(4)), TreeNode(3))
    # Level 0 L->R: [1]
    # Level 1 R->L: [3, 2]
    # Level 2 L->R: [4]
    assert zigzag_level_order(root) == [[1], [3, 2], [4]]


def test_only_right_children_at_one_level():
    #       1
    #      / \
    #     2   3
    #          \
    #           5
    root = TreeNode(1, TreeNode(2), TreeNode(3, None, TreeNode(5)))
    # Level 0 L->R: [1]
    # Level 1 R->L: [3, 2]
    # Level 2 L->R: [5]
    assert zigzag_level_order(root) == [[1], [3, 2], [5]]


def test_duplicate_values():
    #       5
    #      / \
    #     5   5
    root = TreeNode(5, TreeNode(5), TreeNode(5))
    # Level 1 R->L: [5, 5]
    assert zigzag_level_order(root) == [[5], [5, 5]]


def test_negative_values():
    root = TreeNode(-1, TreeNode(-2), TreeNode(-3))
    # Level 1 R->L: [-3, -2]
    assert zigzag_level_order(root) == [[-1], [-3, -2]]


def test_mixed_negative_and_positive():
    #         0
    #        / \
    #      -1    1
    #      / \  / \
    #    -2  -3  2  3
    root = TreeNode(0,
                    TreeNode(-1, TreeNode(-2), TreeNode(-3)),
                    TreeNode(1, TreeNode(2), TreeNode(3)))
    # Level 0 L->R: [0]
    # Level 1 R->L: [1, -1]
    # Level 2 L->R: [-2, -3, 2, 3]
    assert zigzag_level_order(root) == [[0], [1, -1], [-2, -3, 2, 3]]


def test_root_only_with_zero():
    root = TreeNode(0)
    assert zigzag_level_order(root) == [[0]]
