from solution import TreeNode, zigzag_level_order


def test_empty_tree():
    assert zigzag_level_order(None) == []


def test_single_node():
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


def test_single_node_zero():
    root = TreeNode(0)
    assert zigzag_level_order(root) == [[0]]


def test_single_node_negative():
    root = TreeNode(-7)
    assert zigzag_level_order(root) == [[-7]]


def test_two_levels_both_children():
    # Level 0 (L->R): [1]
    # Level 1 (R->L): [3, 2]
    root = TreeNode(1, TreeNode(2), TreeNode(3))
    assert zigzag_level_order(root) == [[1], [3, 2]]


def test_three_levels_perfect():
    # Level 0 (L->R): [1]
    # Level 1 (R->L): [3, 2]
    # Level 2 (L->R): [4, 5, 6, 7]
    root = TreeNode(1,
        TreeNode(2, TreeNode(4), TreeNode(5)),
        TreeNode(3, TreeNode(6), TreeNode(7))
    )
    assert zigzag_level_order(root) == [[1], [3, 2], [4, 5, 6, 7]]


def test_four_levels():
    # Level 0 (L->R): [1]
    # Level 1 (R->L): [3, 2]
    # Level 2 (L->R): [4, 5, 6, 7]
    # Level 3 (R->L): [15, 14, 13, 12, 11, 10, 9, 8]
    root = TreeNode(1,
        TreeNode(2,
            TreeNode(4, TreeNode(8), TreeNode(9)),
            TreeNode(5, TreeNode(10), TreeNode(11))
        ),
        TreeNode(3,
            TreeNode(6, TreeNode(12), TreeNode(13)),
            TreeNode(7, TreeNode(14), TreeNode(15))
        )
    )
    assert zigzag_level_order(root) == [
        [1],
        [3, 2],
        [4, 5, 6, 7],
        [15, 14, 13, 12, 11, 10, 9, 8]
    ]


def test_left_skewed():
    # Each level has one node; direction alternates but single-element lists unchanged
    root = TreeNode(1, TreeNode(2, TreeNode(3, TreeNode(4))))
    assert zigzag_level_order(root) == [[1], [2], [3], [4]]


def test_right_skewed():
    root = TreeNode(10, None, TreeNode(20, None, TreeNode(30)))
    assert zigzag_level_order(root) == [[10], [20], [30]]


def test_only_left_child():
    # Level 0 (L->R): [5]
    # Level 1 (R->L): [3]  (only one child)
    root = TreeNode(5, TreeNode(3))
    assert zigzag_level_order(root) == [[5], [3]]


def test_only_right_child():
    # Level 0 (L->R): [5]
    # Level 1 (R->L): [8]  (only one child)
    root = TreeNode(5, None, TreeNode(8))
    assert zigzag_level_order(root) == [[5], [8]]


def test_negative_values():
    # Level 0 (L->R): [-1]
    # Level 1 (R->L): [-3, -2]
    root = TreeNode(-1, TreeNode(-2), TreeNode(-3))
    assert zigzag_level_order(root) == [[-1], [-3, -2]]


def test_duplicate_values():
    # Level 0 (L->R): [5]
    # Level 1 (R->L): [5, 5]
    # Level 2 (L->R): [5, 5, 5, 5]
    root = TreeNode(5,
        TreeNode(5, TreeNode(5), TreeNode(5)),
        TreeNode(5, TreeNode(5), TreeNode(5))
    )
    assert zigzag_level_order(root) == [[5], [5, 5], [5, 5, 5, 5]]


def test_mixed_children_asymmetric():
    # Level 0 (L->R): [1]
    # Level 1 (R->L): [3, 2]
    # Level 2 (L->R): [4, 6]   (2 has only left child=4, 3 has only right child=6... wait)
    # Actually: node 2 has left=4, node 3 has right=6
    # BFS order at level 2: children of 2 first (left=4), then children of 3 (right=6)
    # Level 2 is even -> L->R: [4, 6]
    root = TreeNode(1,
        TreeNode(2, TreeNode(4), None),
        TreeNode(3, None, TreeNode(6))
    )
    assert zigzag_level_order(root) == [[1], [3, 2], [4, 6]]
