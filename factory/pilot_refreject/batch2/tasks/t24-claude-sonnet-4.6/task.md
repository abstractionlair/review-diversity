# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected **left-to-right**, while nodes at odd-numbered levels are collected **right-to-left**.

## Data Structure

Use the following `TreeNode` class (you must define it in your solution):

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

### Return Type
- A `list` of `list[int]`, where each inner list contains the values of nodes at that level in the appropriate order (left-to-right for even levels, right-to-left for odd levels).

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.
2. **Single node**: A tree with only a root node returns `[[root.val]]` (level 0, left-to-right).
3. **Level 0 (root level)** is even → values collected **left-to-right**.
4. **Level 1** is odd → values collected **right-to-left**.
5. **Level 2** is even → values collected **left-to-right**.
6. **Alternation continues** for all subsequent levels.
7. **Complete binary tree**: All levels are filled; zigzag ordering must be correct at every level.
8. **Left-skewed tree** (every node only has a left child): Each level has exactly one node; all levels return a single-element list regardless of direction.
9. **Right-skewed tree** (every node only has a right child): Same as left-skewed — each level has one node.
10. **Unbalanced tree**: Levels may have varying numbers of nodes; zigzag ordering must still be applied correctly per level.
11. **Nodes with the same value**: Duplicate values are allowed; they must appear in the output in the correct zigzag order.
12. **Negative values**: Node values may be negative integers; they must be handled correctly.
13. The function must NOT modify the input tree.

## Examples

### Example 1
```
    1
   / \
  2   3
 / \ / \
4  5 6  7
```
- Level 0: [1]         (left-to-right)
- Level 1: [3, 2]      (right-to-left)
- Level 2: [4, 5, 6, 7] (left-to-right)

Result: `[[1], [3, 2], [4, 5, 6, 7]]`

### Example 2
```
    1
   /
  2
   \
    3
```
- Level 0: [1]   (left-to-right)
- Level 1: [2]   (right-to-left, only one element)
- Level 2: [3]   (left-to-right, only one element)

Result: `[[1], [2], [3]]`
