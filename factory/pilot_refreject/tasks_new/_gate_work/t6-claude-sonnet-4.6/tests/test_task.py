import pytest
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


# --- Edge cases ---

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


# --- Direction tests ---

def test_two_levels_direction():
    # Root has two children; level 1 must be right-to-left
    root = build_tree([1, 2, 3])
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2]]


def test_three_levels_direction():
    # Level 0: left-to-right, Level 1: right-to-left, Level 2: left-to-right
    root = build_tree([3, 9, 20, None, None, 15, 7])
    result = zigzag_level_order(root)
    assert result == [[3], [20, 9], [15, 7]]


def test_three_levels_example2():
    root = build_tree([1, 2, 3, 4, 5, None, 6])
    result = zigzag_level_order(root)
    assert result == [[1], [3, 2], [4, 5, 6]]


def test_four_levels_alternation():
    # Build a complete 4-level tree: 1..15
    root = build_tree([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15])
    result = zigzag_level_order(root)
    # Level 0 (depth 0, L→R): [1]
    # Level 1 (depth 1, R→L): [3, 2]
    # Level 2 (depth 2, L→R): [4, 5, 6, 7]
    # Level 3 (depth 3, R→L): [15, 14, 13, 12, 11, 10, 9, 8]
    assert result[0] == [1]
    assert result[1] == [3, 2]
    assert result[2] == [4, 5, 6, 7]
    assert result[3] == [15, 14, 13, 12, 11, 10, 9, 8]


# --- Unbalanced / skewed trees ---

def test_left_skewed_tree():
    # Each node only has a left child
    root = TreeNode(1)
    root.left = TreeNode(2)
    root.left.left = TreeNode(3)
    root.left.left.left = TreeNode(4)
    result = zigzag_level_order(root)
    assert result == [[1], [2], [3], [4]]


def test_right_skewed_tree():
    root = TreeNode(10)
    root.right = TreeNode(20)
    root.right.right = TreeNode(30)
    result = zigzag_level_order(root)
    assert result == [[10], [20], [30]]


def test_unbalanced_tree():
    # Left subtree is deeper than right
    root = build_tree([1, 2, 3, 4, None, None, None])
    result = zigzag_level_order(root)
    # Level 0 L→R: [1]
    # Level 1 R→L: [3, 2]
    # Level 2 L→R: [4]
    assert result == [[1], [3, 2], [4]]


def test_negative_values_preserved():
    root = build_tree([-1, -2, -3, -4, -5, -6, -7])
    result = zigzag_level_order(root)
    assert result[0] == [-1]
    assert result[1] == [-3, -2]
    assert result[2] == [-4, -5, -6, -7]


def test_mixed_positive_negative_zero():
    root = build_tree([0, -1, 1, -2, 2, -3, 3])
    result = zigzag_level_order(root)
    assert result[0] == [0]
    assert result[1] == [1, -1]
    assert result[2] == [-2, 2, -3, 3]
