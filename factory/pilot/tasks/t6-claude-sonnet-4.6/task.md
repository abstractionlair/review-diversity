# Task: Zigzag Level-Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level-order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected left-to-right, while nodes at odd-numbered levels are collected right-to-left.

## Data Structure

Use the provided `TreeNode` class:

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

Given the `root` of a binary tree, return a list of lists of integers representing the zigzag level-order traversal of its nodes' values.

- **Level 0** (root level): left → right
- **Level 1**: right → left
- **Level 2**: left → right
- And so on, alternating at each level.

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.
2. **Single node**: A tree with only a root node returns `[[root.val]]`.
3. **Left-skewed tree**: A tree where every node only has a left child. Each level has exactly one node; the direction alternates but since there is only one node per level, the output is the same as normal level-order traversal.
4. **Right-skewed tree**: Same as left-skewed — alternating direction doesn't change single-element levels.
5. **Perfect binary tree**: All levels are fully populated. Even levels are left-to-right, odd levels are right-to-left.
6. **Level 0 (root) is always left-to-right** (even index → left-to-right).
7. **Level 1 is always right-to-left** (odd index → right-to-left).
8. **Nodes with only one child**: The traversal still correctly collects the single child at the next level with the appropriate direction.
9. **Negative and zero values**: Node values may be any integer (negative, zero, or positive); these are included as-is in the output.
10. **Large tree (multiple levels)**: The function correctly alternates direction for at least 4 levels.
11. **Duplicate values**: Multiple nodes with the same value are all included in the output in the correct order.

## Return Type

`list[list[int]]` — a list where each element is a list of integers for one level of the tree, in zigzag order.

## Error Behavior

- No special error handling is required for invalid inputs beyond `None` (which returns `[]`).
- Assume all node values are integers.
