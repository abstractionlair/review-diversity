from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def zigzag_level_order(root):
    """
    Perform a zigzag level order traversal of a binary tree.

    Even levels (0, 2, 4, ...) are collected left-to-right.
    Odd levels (1, 3, 5, ...) are collected right-to-left.

    Args:
        root: The root TreeNode, or None for an empty tree.

    Returns:
        A list of lists of integers, one per level.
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

            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)

        # Even levels: left-to-right (natural order)
        # Odd levels: right-to-left (reversed)
        if level % 2 == 1:
            level_values = level_values[::-1]

        result.append(level_values)
        level += 1

    return result
