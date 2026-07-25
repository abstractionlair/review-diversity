# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level-order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected left-to-right, and nodes at odd-numbered levels are collected right-to-left.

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

### Return Value
- A `list` of `list[int]`, where each inner list contains the node values at that level in the appropriate order.
- Returns an empty list `[]` if `root` is `None`.

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return `[]`.
2. **Single node**: A tree with only a root node returns `[[root.val]]`.
3. **Level 0 (root level)** is collected **left-to-right**.
4. **Level 1** is collected **right-to-left**.
5. **Level 2** is collected **left-to-right**.
6. The direction alternates at every level: even levels (0, 2, 4, …) go left-to-right; odd levels (1, 3, 5, …) go right-to-left.
7. **Complete binary trees**: All levels are fully populated and the zigzag order is applied correctly.
8. **Unbalanced / skewed trees**: Trees where some nodes have only one child. The traversal must still produce correct per-level results even when a level has only one node.
9. **Left-skewed tree** (every node only has a left child): Each level has exactly one node; even levels are trivially left-to-right and odd levels are trivially right-to-left (single-element lists are the same either way, but the level ordering must still be correct).
10. **Right-skewed tree** (every node only has a right child): Same as left-skewed regarding single-element levels.
11. **Mixed tree**: A tree with some nodes having two children and some having one child. All levels must be correctly zigzagged.
12. The function must not modify the input tree.
13. Node values may be **negative integers**.
14. A tree may have **duplicate values**; all occurrences must appear in the output.

## Example

Given the tree:
```
        1
       / \
      2   3
     / \ / \
    4  5 6  7
```

The zigzag level-order traversal returns:
```
[[1], [3, 2], [4, 5, 6, 7]]
```

- Level 0: `[1]` (left-to-right)
- Level 1: `[3, 2]` (right-to-left)
- Level 2: `[4, 5, 6, 7]` (left-to-right)
