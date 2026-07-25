from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def zigzag_level_order(root: "TreeNode | None") -> list[list[int]]:
    """
    Perform a zigzag level-order traversal of a binary tree.

    Even-numbered levels (0, 2, 4, ...) are collected left-to-right.
    Odd-numbered levels (1, 3, 5, ...) are collected right-to-left.

    Returns a list of lists of node values, one inner list per level.
    Returns [] if root is None.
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

        # Even levels: left-to-right (keep as-is)
        # Odd levels: right-to-left (reverse)
        if level % 2 == 1:
            level_values.reverse()

        result.append(level_values)
        level += 1

    return result
