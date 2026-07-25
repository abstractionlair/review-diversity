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

Given the `root` of a binary tree, return a list of lists where each inner list contains the node values at that level, collected in zigzag order:

- **Level 0** (root level): left → right
- **Level 1**: right → left
- **Level 2**: left → right
- **Level 3**: right → left
- … and so on (alternating each level)

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.
2. **Single node**: A tree with only a root node returns `[[root.val]]`.
3. **Level 0 is always left-to-right**: The root's level is always collected in left-to-right order.
4. **Level 1 is right-to-left**: Children of the root are collected right-to-left (i.e., right child value before left child value).
5. **Level 2 is left-to-right**: Grandchildren are collected left-to-right.
6. **The zigzag alternation continues for all levels**, no matter how deep the tree.
7. **Nodes with only one child**: If a node has only a left child or only a right child, the missing child is simply absent from that level's list. The zigzag direction still applies.
8. **Left-skewed tree** (every node has only a left child): Each level has exactly one node; all levels return a single-element list. The zigzag direction still applies (but is unobservable since each level has one element).
9. **Right-skewed tree** (every node has only a right child): Same as left-skewed — each level has one element.
10. **Perfect binary tree**: All levels are fully populated; zigzag directions are applied correctly at every level.
11. **The original tree structure must not be modified** by the function.
12. **Return type**: Always a `list` of `list` of `int`. Never `None`.

## Examples

### Example 1
```
        1
       / \
      2   3
     / \ / \
    4  5 6  7
```
- Level 0: [1]         (left → right)
- Level 1: [3, 2]      (right → left)
- Level 2: [4, 5, 6, 7] (left → right)

Result: `[[1], [3, 2], [4, 5, 6, 7]]`

### Example 2
```
    1
   /
  2
   \
    3
```
- Level 0: [1]   (left → right)
- Level 1: [2]   (right → left, only one node)
- Level 2: [3]   (left → right, only one node)

Result: `[[1], [2], [3]]`

### Example 3 (single node)
```
5
```
Result: `[[5]]`

### Example 4 (empty)
Result: `[]`
