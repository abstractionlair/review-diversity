import pytest
from solution import TreeNode, zigzag_level_order


# ── helpers ──────────────────────────────────────────────────────────────────

def make_tree(values: list) -> TreeNode | None:
    """Build a binary tree from a level-order list (None = missing node)."""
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


# ── tests ─────────────────────────────────────────────────────────────────────

def test_empty_tree_returns_empty_list():
    """Empty tree (None root) must return []."""
    assert zigzag_level_order(None) == []


def test_single_node():
    """Single node tree returns [[val]]."""
    root = TreeNode(42)
    assert zigzag_level_order(root) == [[42]]


def test_example_three_levels():
    """Classic example: root 3 with children 9 and 20, 20 has children 15 and 7."""
    root = make_tree([3, 9, 20, None, None, 15, 7])
    result = zigzag_level_order(root)
    assert result == [[3], [20, 9], [15, 7]]


def test_level_0_is_left_to_right():
    """Root level (level 0) is always left-to-right (single element, trivially)."""
    root = TreeNode(99)
    result = zigzag_level_order(root)
    assert result[0] == [99]


def test_level_1_is_right_to_left():
    """Level 1 children appear right-to-left."""
    #     1
    #    / \
    #   2   3
    root = make_tree([1, 2, 3])
    result = zigzag_level_order(root)
    assert result[1] == [3, 2]


def test_level_2_is_left_to_right():
    """Level 2 (grandchildren) appear left-to-right."""
    #       1
    #      / \
    #     2   3
    #    / \   \
    #   4   5   6
    root = make_tree([1, 2, 3, 4, 5, None, 6])
    result = zigzag_level_order(root)
    assert result[2] == [4, 5, 6]


def test_four_levels_alternating():
    """Four-level complete tree has correct zigzag at every level."""
    #            1
    #          /   \
    #         2     3
    #        / \   / \
    #       4   5 6   7
    #      / \
    #     8   9
    root = make_tree([1, 2, 3, 4, 5, 6, 7, 8, 9])
    result = zigzag_level_order(root)
    assert result[0] == [1]           # left-to-right
    assert result[1] == [3, 2]        # right-to-left
    assert result[2] == [4, 5, 6, 7]  # left-to-right
    assert result[3] == [9, 8]        # right-to-left


def test_right_spine():
    """Right-spine tree: each node has only a right child."""
    root = TreeNode(1)
    root.right = TreeNode(2)
    root.right.right = TreeNode(3)
    root.right.right.right = TreeNode(4)
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_left_spine():
    """Left-spine tree: each node has only a left child."""
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.left.left = TreeNode(3)
    root.left.left.left = TreeNode(4)
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_only_left_child():
    """Parent with only a left child contributes that child to the next level."""
    root = TreeNode(10)
    root.left = TreeNode(20)
    result = zigzag_level_order(root)
    assert result == [[10], [20]]


def test_only_right_child():
    """Parent with only a right child contributes that child to the next level."""
    root = TreeNode(10)
    root.right = TreeNode(30)
    result = zigzag_level_order(root)
    assert result == [[10], [30]]


def test_duplicate_values():
    """Duplicate node values are preserved; order is positional."""
    #     5
    #    / \
    #   5   5
    root = make_tree([5, 5, 5])
    result = zigzag_level_order(root)
    assert result == [[5], [5, 5]]


def test_return_type_is_list_of_lists():
    """Return value must be a list of lists (even for a single node)."""
    root = TreeNode(1)
    result = zigzag_level_order(root)
    assert isinstance(result, list)
    assert all(isinstance(level, list) for level in result)


def test_mixed_unbalanced_tree():
    """Unbalanced tree where levels have varying numbers of nodes."""
    #       1
    #      /
    #     2
    #    / \
    #   3   4
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.left.left = TreeNode(3)
    root.left.right = TreeNode(4)
    result = zigzag_level_order(root)
    assert result[0] == [1]       # level 0: left-to-right
    assert result[1] == [2]       # level 1: right-to-left (only one element)
    assert result[2] == [3, 4]    # level 2: left-to-right
