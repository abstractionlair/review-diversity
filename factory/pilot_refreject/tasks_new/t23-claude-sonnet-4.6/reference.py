from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def zigzag_level_order(root: "TreeNode | None") -> list[list[int]]:
    """
    Perform a zigzag level order traversal of a binary tree.

    Even levels (0, 2, 4, ...) are collected left-to-right.
    Odd levels (1, 3, 5, ...) are collected right-to-left.

    Returns a list of lists, one per level.
    """
    if root is None:
        return []

    result = []
    queue = deque([root])
    level = 0

    while queue:
        level_size = len(queue)
        level_nodes = []

        for _ in range(level_size):
            node = queue.popleft()
            level_nodes.append(node.val)

            if node.left:
                queue.append(node.left)
            if node.right:
                queue.append(node.right)

        # Even levels: left-to-right (keep as-is)
        # Odd levels: right-to-left (reverse)
        if level % 2 == 1:
            level_nodes.reverse()

        result.append(level_nodes)
        level += 1

    return result
