from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def zigzag_level_order(root: "TreeNode | None") -> list[list[int]]:
    """
    Perform a zigzag level order traversal of a binary tree.

    Odd levels (1, 3, 5, ...) are collected left-to-right.
    Even levels (2, 4, 6, ...) are collected right-to-left.

    Returns a list of lists of integers.
    """
    if root is None:
        return []

    result = []
    queue = deque([root])
    level = 1  # Start at level 1 (odd → left-to-right)

    while queue:
        level_size = len(queue)
        level_values = []

        for _ in range(level_size):
            node = queue.popleft()
            level_values.append(node.val)

            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)

        # Odd levels: left-to-right (keep as-is)
        # Even levels: right-to-left (reverse)
        if level % 2 == 0:
            level_values.reverse()

        result.append(level_values)
        level += 1

    return result
