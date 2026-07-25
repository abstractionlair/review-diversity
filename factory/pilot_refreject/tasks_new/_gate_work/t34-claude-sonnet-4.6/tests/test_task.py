from solution import TreeNode, zigzag_level_order


def test_empty_tree():
    assert zigzag_level_order(None) == []


def test_single_node():
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


def test_two_levels_left_right():
    # Root with two children
    #     1
    #    / \
    #   2   3
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2]]


def test_three_levels_example():
    #        1
    #       / \
    #      2   3
    #     / \   \
    #    4   5   6
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4), TreeNode(5)),
                    TreeNode(3, None, TreeNode(6)))
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5, 6]]


def test_level_directions_four_levels():
    #          1
    #         / \
    #        2   3
    #       /     \
    #      4       5
    #     /         \
    #    6           7
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4, TreeNode(6), None), None),
                    TreeNode(3, None, TreeNode(5, None, TreeNode(7))))
    result = zigzag_level_order(root)
    # Level 0 (L->R): [1]
    # Level 1 (R->L): [3, 2]
    # Level 2 (L->R): [4, 5]
    # Level 3 (R->L): [7, 6]
    assert result == [[1], [3, 2], [4, 5], [7, 6]]


def test_right_skewed_tree():
    # 1 -> 2 -> 3 -> 4 (all right children)
    root = TreeNode(1, None, TreeNode(2, None, TreeNode(3, None, TreeNode(4))))
    result = zigzag_level_order(root)
    # Level 0 (L->R): [1]
    # Level 1 (R->L): [2]
    # Level 2 (L->R): [3]
    # Level 3 (R->L): [4]
    assert result == [[1], [2], [3], [4]]


def test_left_skewed_tree():
    # 1 -> 2 -> 3 -> 4 (all left children)
    root = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4), None), None), None)
    result = zigzag_level_order(root)
    # Level 0 (L->R): [1]
    # Level 1 (R->L): [2]
    # Level 2 (L->R): [3]
    # Level 3 (R->L): [4]
    assert result == [[1], [2], [3], [4]]


def test_asymmetric_tree_only_left():
    #     1
    #    /
    #   2
    #  /
    # 3
    root = TreeNode(1, TreeNode(2, TreeNode(3), None), None)
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3]]


def test_asymmetric_tree_only_right():
    #   1
    #    \
    #     2
    #      \
    #       3
    root = TreeNode(1, None, TreeNode(2, None, TreeNode(3)))
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3]]


def test_wide_level():
    # Complete binary tree with 3 levels
    #            1
    #          /   \
    #         2     3
    #        / \   / \
    #       4   5 6   7
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4), TreeNode(5)),
                    TreeNode(3, TreeNode(6), TreeNode(7)))
    result = zigzag_level_order(root)
    # Level 0 (L->R): [1]
    # Level 1 (R->L): [3, 2]
    # Level 2 (L->R): [4, 5, 6, 7]
    assert result == [[1], [3, 2], [4, 5, 6, 7]]


def test_five_levels():
    # Build a complete-ish tree 5 levels deep
    #               1
    #             /   \
    #           2       3
    #          / \     / \
    #         4   5   6   7
    #        /
    #       8
    #      /
    #     9
    root = TreeNode(1,
                    TreeNode(2,
                             TreeNode(4, TreeNode(8, TreeNode(9), None), None),
                             TreeNode(5)),
                    TreeNode(3, TreeNode(6), TreeNode(7)))
    result = zigzag_level_order(root)
    # Level 0 (L->R): [1]
    # Level 1 (R->L): [3, 2]
    # Level 2 (L->R): [4, 5, 6, 7]
    # Level 3 (R->L): [8]
    # Level 4 (L->R): [9]
    assert result == [[1], [3, 2], [4, 5, 6, 7], [8], [9]]


def test_return_type_is_list_of_lists():
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    result = zigzag_level_order(root)
    assert isinstance(result, list)
    for level in result:
        assert isinstance(level, list)
        for val in level:
            assert isinstance(val, int)


def test_odd_level_order_is_reversed_actual_positions():
    # Ensure odd levels are truly reversed by position, not just any permutation
    #       1
    #      / \
    #     2   3
    #    /     \
    #   4       5
    # Level 2 (even, L->R): left subtree node 4 comes before right subtree node 5
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4), None),
                    TreeNode(3, None, TreeNode(5)))
    result = zigzag_level_order(root)
    # Level 0: [1]
    # Level 1 (R->L): [3, 2]  (3 is right child, 2 is left child)
    # Level 2 (L->R): [4, 5]  (4 is under left, 5 is under right)
    assert result == [[1], [3, 2], [4, 5]]
