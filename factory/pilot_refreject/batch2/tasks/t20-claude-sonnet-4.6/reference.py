from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def zigzag_level_order(root):
    """
    Perform a zigzag level order traversal of a binary tree.

    Even-numbered levels (0-indexed) are collected left-to-right;
    odd-numbered levels are collected right-to-left.

    Args:
        root: The root TreeNode of the binary tree, or None.

    Returns:
        A list of lists of int representing each level in zigzag order.
    """
    if root is None:
        return []

    result = []
    queue = deque([root])
    level = 0

    while queue:
        level_size = len(queue)
        current_level = []

        for _ in range(level_size):
            node = queue.popleft()
            current_level.append(node.val)
            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)

        # Even levels: left-to-right (keep as-is)
        # Odd levels: right-to-left (reverse)
        if level % 2 == 1:
            current_level.reverse()

        result.append(current_level)
        level += 1

    return result
