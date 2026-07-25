# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected left-to-right, and nodes at odd-numbered levels are collected right-to-left.

## Data Structure

Use the following `TreeNode` class (you must define it in your `solution.py`):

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

Given the `root` of a binary tree, return a list of lists, where each inner list contains the node values at that level, ordered according to the zigzag rule:

- **Level 0** (root level): left → right
- **Level 1**: right → left
- **Level 2**: left → right
- And so on, alternating per level.

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.
2. **Single node**: A tree with only a root returns `[[root.val]]`.
3. **Even levels (0, 2, 4, …)** are ordered left-to-right.
4. **Odd levels (1, 3, 5, …)** are ordered right-to-left.
5. **Complete binary tree**: All levels must be collected; no level is skipped.
6. **Unbalanced/skewed tree**: A tree where nodes only have left children (or only right children) must still produce one value per level.
7. **Multiple nodes at a level with no children**: Leaf nodes at a level produce no entries in subsequent levels.
8. **The original tree structure must not be modified** by the traversal.
9. **Each level's list is independent**: Mutating one returned inner list must not affect others.
10. **Nodes with value 0** must be included (0 is a valid node value, not a sentinel).

## Examples

### Example 1
```
        3
       / \
      9   20
         /  \
        15    7
```
Input: root of the above tree  
Output: `[[3], [20, 9], [15, 7]]`

### Example 2
```
    1
   / \
  2   3
 / \   \
4   5   6
```
Input: root of the above tree  
Output: `[[1], [3, 2], [4, 5, 6]]`

### Example 3
Single node with value `0`:  
Output: `[[0]]`

### Example 4
Left-skewed tree: 1 → 2 → 3 (each node only has a left child):  
Output: `[[1], [2], [3]]`

## Error Behavior

- The function accepts only a `TreeNode` or `None` as input. No validation of other input types is required.
