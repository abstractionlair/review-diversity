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

    Odd levels (1, 3, 5, …) are collected left-to-right;
    even levels (2, 4, 6, …) are collected right-to-left.
    """
    if root is None:
        return []

    result: list[list[int]] = []
    queue: deque[TreeNode] = deque([root])
    left_to_right = True  # level 1 is left-to-right

    while queue:
        level_size = len(queue)
        level_vals: list[int] = []

        for _ in range(level_size):
            node = queue.popleft()
            level_vals.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)

        if left_to_right:
            result.append(level_vals)
        else:
            result.append(level_vals[::-1])

        left_to_right = not left_to_right

    return result
