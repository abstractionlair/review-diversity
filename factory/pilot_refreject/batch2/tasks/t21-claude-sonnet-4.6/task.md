# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level-order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected left-to-right, and nodes at odd-numbered levels are collected right-to-left.

## Data Structure

You are provided with a `TreeNode` class:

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

## Description

Given the `root` of a binary tree, return a list of lists of integers. Each inner list contains the values of nodes at that level, in zigzag order:

- **Level 0** (root level): left → right
- **Level 1**: right → left
- **Level 2**: left → right
- And so on, alternating each level.

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.
2. **Single node**: A tree with only a root node returns `[[root.val]]`.
3. **Even levels (0, 2, 4, …)** are traversed left-to-right.
4. **Odd levels (1, 3, 5, …)** are traversed right-to-left.
5. **Complete binary tree**: The function must correctly handle a complete binary tree with multiple levels.
6. **Unbalanced/skewed tree**: A tree where all nodes are only left children (or only right children) must be handled correctly — each level has exactly one node.
7. **Mixed tree**: A tree with some levels having more nodes than others must produce correctly-sized inner lists at each level.
8. **No mutation**: The original tree structure must not be modified by the traversal.
9. **Return type**: Always returns a `list` of `list` of `int`. Each inner list contains `int` values (not `TreeNode` objects).
10. **Node values may be negative or zero**: The function must handle any integer node values correctly.

## Example

Given the tree:
```
        1
       / \
      2   3
     / \ / \
    4  5 6  7
```

The zigzag traversal returns:
```
[[1], [3, 2], [4, 5, 6, 7]]
```

- Level 0: [1]  (left → right)
- Level 1: [3, 2]  (right → left)
- Level 2: [4, 5, 6, 7]  (left → right)
