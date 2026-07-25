# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected left-to-right, and nodes at odd-numbered levels are collected right-to-left.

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

Given the `root` of a binary tree, return a list of lists of integers. Each inner list contains the node values at one level of the tree, ordered according to the zigzag rule:

- **Level 0** (root level): left → right
- **Level 1**: right → left
- **Level 2**: left → right
- And so on, alternating for each subsequent level.

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.
2. **Single node**: A tree with only a root returns `[[root.val]]`.
3. **Level 0 (root)** is always left-to-right (i.e., just `[root.val]`).
4. **Level 1** is right-to-left: if the root has children `left` and `right`, the level-1 list is `[right.val, left.val]`.
5. **Level 2** is left-to-right again.
6. The zigzag direction strictly alternates with each level, regardless of how many nodes are at a level.
7. **Missing children**: If a node has only a left child or only a right child, only that child's value appears in its level's list (ordered according to the zigzag rule for that level).
8. **Deep trees**: The zigzag rule applies correctly for trees of arbitrary depth.
9. **Duplicate values**: Nodes may have duplicate integer values; all values are included in output.
10. **Nodes with the same value at multiple levels** are treated independently.
11. The function must not mutate the input tree.

## Examples

### Example 1
```
Tree:
        3
       / \
      9  20
        /  \
       15   7

zigzag_level_order(root) == [[3], [20, 9], [15, 7]]
```

### Example 2
```
Tree:
    1
   / \
  2   3
 / \   \
4   5   6

zigzag_level_order(root) == [[1], [3, 2], [4, 5, 6]]
```

### Example 3
```
Single node tree with val=42:
zigzag_level_order(root) == [[42]]
```

### Example 4
```
Empty tree:
zigzag_level_order(None) == []
```
