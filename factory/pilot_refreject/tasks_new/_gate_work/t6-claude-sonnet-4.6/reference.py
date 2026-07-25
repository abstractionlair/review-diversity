from collections import deque


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


def zigzag_level_order(root: "TreeNode | None") -> list[list[int]]:
    """
    Return zigzag level-order traversal of a binary tree.
    Even depths (0, 2, 4, ...) are left-to-right;
    odd depths (1, 3, 5, ...) are right-to-left.
    """
    if root is None:
        return []

    result = []
    queue = deque([root])
    depth = 0

    while queue:
        level_size = len(queue)
        level_vals = []

        for _ in range(level_size):
            node = queue.popleft()
            level_vals.append(node.val)
            if node.left is not None:
                queue.append(node.left)
            if node.right is not None:
                queue.append(node.right)

        # Even depth: left-to-right (keep as-is)
        # Odd depth: right-to-left (reverse)
        if depth % 2 == 1:
            level_vals.reverse()

        result.append(level_vals)
        depth += 1

    return result
