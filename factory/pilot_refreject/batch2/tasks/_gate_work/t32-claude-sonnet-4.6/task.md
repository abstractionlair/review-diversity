# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected left-to-right, and nodes at odd-numbered levels are collected right-to-left.

## Data Structure

Use the following `TreeNode` class exactly as specified:

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
```

## Function Signature

```python
def zigzag_level_order(root: TreeNode | None) -> list[list[int]]:
    ...
```

### Parameters
- `root`: The root node of a binary tree, or `None` for an empty tree.

### Return Value
A list of lists of integers. Each inner list contains the node values at one level of the tree, ordered according to the zigzag rule.

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.
2. **Single node**: A tree with only a root node returns `[[root.val]]`.
3. **Level 0 (root level)** is collected **left-to-right**.
4. **Level 1** is collected **right-to-left**.
5. **Level 2** is collected **left-to-right**.
6. The pattern alternates: even levels → left-to-right; odd levels → right-to-left.
7. **Complete binary tree**: All levels must be correctly traversed in zigzag order.
8. **Unbalanced / skewed tree**: A tree that is entirely left-skewed or right-skewed must still produce one value per level.
9. **Tree with only left children**: Each level contains exactly one node; zigzag direction still alternates per level (though single-node levels look the same regardless of direction).
10. **Tree with only right children**: Same as above.
11. **Non-symmetric tree**: When a level has nodes on one side only (e.g., all children are on the left subtree), the zigzag reversal still applies to whatever nodes exist at that level.
12. **Multiple nodes at a level with no children**: Leaf nodes at the same level are included in the correct order for that level's direction.
13. The function must **not mutate** the input tree.
14. The returned inner lists must be plain Python `list` objects (not `deque` or other types).

## Example

```
        1
       / \
      2   3
     / \   \
    4   5   6
```

- Level 0: [1]          (left-to-right)
- Level 1: [3, 2]       (right-to-left)
- Level 2: [4, 5, 6]    (left-to-right)

Expected output: `[[1], [3, 2], [4, 5, 6]]`

```
        1
       / \
      2   3
```

Expected output: `[[1], [3, 2]]`
