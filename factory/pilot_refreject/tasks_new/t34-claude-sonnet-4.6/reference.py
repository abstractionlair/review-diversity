from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def zigzag_level_order(root: "TreeNode | None") -> list[list[int]]:
    """
    Perform a zigzag level-order traversal of a binary tree.

    Even levels (0-indexed) are collected left-to-right;
    odd levels are collected right-to-left.
    """
    if root is None:
        return []

    result = []
    queue = deque([root])
    level = 0

    while queue:
        level_size = len(queue)
        level_values = []

        for _ in range(level_size):
            node = queue.popleft()
            level_values.append(node.val)

            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)

        # Even levels: left-to-right (keep as-is)
        # Odd levels: right-to-left (reverse)
        if level % 2 == 1:
            level_values = level_values[::-1]

        result.append(level_values)
        level += 1

    return result
