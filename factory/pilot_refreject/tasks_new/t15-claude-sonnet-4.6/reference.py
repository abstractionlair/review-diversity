from __future__ import annotations
from collections import deque


class TreeNode:
    def __init__(self, val: int = 0, left: "TreeNode | None" = None, right: "TreeNode | None" = None):
        self.val = val
        self.left = left
        self.right = right


def zigzag_level_order(root: TreeNode | None) -> list[list[int]]:
    """
    Return the zigzag level order traversal of a binary tree.

    Odd levels (1st, 3rd, …) are collected left-to-right.
    Even levels (2nd, 4th, …) are collected right-to-left.
    """
    if root is None:
        return []

    result: list[list[int]] = []
    queue: deque[TreeNode] = deque([root])
    left_to_right = True  # Level 1 goes left-to-right

    while queue:
        level_size = len(queue)
        level_values: list[int] = []

        for _ in range(level_size):
            node = queue.popleft()
            level_values.append(node.val)

            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)

        if left_to_right:
            result.append(level_values)
        else:
            result.append(level_values[::-1])

        left_to_right = not left_to_right

    return result
