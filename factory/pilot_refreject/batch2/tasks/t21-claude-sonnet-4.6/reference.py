from __future__ import annotations
from collections import deque


class TreeNode:
    def __init__(self, val: int = 0, left: TreeNode | None = None, right: TreeNode | None = None):
        self.val = val
        self.left = left
        self.right = right


def zigzag_level_order(root: TreeNode | None) -> list[list[int]]:
    """
    Perform a zigzag level-order traversal of a binary tree.

    Even-numbered levels (0, 2, 4, ...) are collected left-to-right.
    Odd-numbered levels (1, 3, 5, ...) are collected right-to-left.

    Returns a list of lists of integers.
    """
    if root is None:
        return []

    result: list[list[int]] = []
    queue: deque[TreeNode] = deque([root])
    level_index = 0

    while queue:
        level_size = len(queue)
        level_vals: list[int] = []

        for _ in range(level_size):
            node = queue.popleft()
            level_vals.append(node.val)

            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)

        # Even levels: left-to-right (keep as-is)
        # Odd levels: right-to-left (reverse)
        if level_index % 2 == 1:
            level_vals.reverse()

        result.append(level_vals)
        level_index += 1

    return result
