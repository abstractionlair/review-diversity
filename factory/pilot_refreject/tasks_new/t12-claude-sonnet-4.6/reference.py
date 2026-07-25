from __future__ import annotations
from collections import deque


class TreeNode:
    def __init__(self, val: int = 0, left: "TreeNode | None" = None, right: "TreeNode | None" = None):
        self.val = val
        self.left = left
        self.right = right


def zigzag_level_order(root: TreeNode | None) -> list[list[int]]:
    """
    Perform a zigzag level-order traversal of a binary tree.

    Even-numbered levels (0-indexed) are collected left-to-right.
    Odd-numbered levels are collected right-to-left.

    Returns a list of lists, one per level, with node values in the
    appropriate direction.
    """
    if root is None:
        return []

    result: list[list[int]] = []
    queue: deque[TreeNode] = deque([root])
    level: int = 0

    while queue:
        level_size = len(queue)
        level_nodes: list[int] = []

        for _ in range(level_size):
            node = queue.popleft()
            level_nodes.append(node.val)
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)

        # Even levels: left-to-right (keep as-is)
        # Odd levels: right-to-left (reverse)
        if level % 2 == 1:
            level_nodes.reverse()

        result.append(level_nodes)
        level += 1

    return result
