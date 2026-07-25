# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected left-to-right, and nodes at odd-numbered levels are collected right-to-left.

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

## What the function must do

Given the `root` of a binary tree, return a list of lists where each inner list contains the node values at that level, ordered according to the zigzag rule:

- **Level 0** (root level): left → right
- **Level 1**: right → left
- **Level 2**: left → right
- And so on, alternating per level.

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.
2. **Single node**: A tree with only a root node returns `[[root.val]]`.
3. **Even levels (0, 2, 4, …)** are traversed left-to-right (the natural order).
4. **Odd levels (1, 3, 5, …)** are traversed right-to-left (reversed).
5. **Complete binary tree**: All levels must be correctly ordered, including the last level.
6. **Left-skewed tree** (every node only has a left child): Each level has exactly one node; all levels are returned correctly.
7. **Right-skewed tree** (every node only has a right child): Each level has exactly one node; all levels are returned correctly.
8. **Unbalanced tree**: Nodes that exist only on one side at a given level must still appear in the correct zigzag position.
9. **Duplicate values**: Trees containing duplicate node values must be handled correctly — values are not unique identifiers.
10. **The function must not modify the input tree.**

## Return Type

`list[list[int]]` — a list of integer lists, one per level, from top to bottom.

## Error Behavior

- The function accepts `None` as `root` (empty tree) and returns `[]`.
- No other error conditions need to be handled (inputs are always valid `TreeNode` instances or `None`).
