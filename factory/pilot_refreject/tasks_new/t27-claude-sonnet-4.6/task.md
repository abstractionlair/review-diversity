# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level-order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected left-to-right, and nodes at odd-numbered levels are collected right-to-left.

## Data Structure

Use the provided `TreeNode` class to represent nodes in the binary tree:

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
- A `list` of `list[int]`, where each inner list contains the node values at that level in the appropriate order (left-to-right for even levels, right-to-left for odd levels).

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.
2. **Single node**: A tree with only a root node returns `[[root.val]]` (level 0 is even, so left-to-right, which is just the single value).
3. **Level 0 (root level)** is even-indexed → collect **left-to-right**.
4. **Level 1** is odd-indexed → collect **right-to-left**.
5. **Level 2** is even-indexed → collect **left-to-right**.
6. The pattern alternates for every subsequent level.
7. **Missing children**: If a node has only a left child or only a right child, only the existing child appears in the next level's list. The traversal must still correctly handle zigzag ordering for that level.
8. **Complete binary tree**: All levels should be traversed correctly with proper zigzag ordering.
9. **Unbalanced/skewed tree**: A tree where every node only has a left child (or only a right child) should still produce one element per level, each in its own list.
10. **Duplicate values**: Nodes may have duplicate integer values; all must appear in output in the correct order.
11. **Negative values**: Node values may be negative integers; they must appear correctly in the output.
12. **Large trees**: The function must handle trees with multiple levels correctly, alternating direction at each level.

## Example

```
Tree:
        3
       / \
      9   20
         /  \
        15    7

zigzag_level_order(root) =>
[
  [3],        # level 0: left-to-right
  [20, 9],    # level 1: right-to-left
  [15, 7]     # level 2: left-to-right
]
```

## Notes
- Do **not** use any third-party libraries; stdlib only.
- The `TreeNode` class must be defined in your `solution.py` and exported alongside `zigzag_level_order`.
