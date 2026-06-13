# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected left-to-right, while nodes at odd-numbered levels are collected right-to-left.

## Data Structure

You will work with the following `TreeNode` class:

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
- `root`: The root of a binary tree, or `None` for an empty tree.

### Return Value
- A `list` of `list[int]`, where each inner list contains the node values at that level in zigzag order.
- Returns an empty list `[]` if the tree is empty (`root` is `None`).

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return `[]`.

2. **Single node**: A tree with only a root node returns `[[root.val]]`.

3. **Level 0 (root level)** is collected **left-to-right** (even index → left-to-right).

4. **Level 1** is collected **right-to-left** (odd index → right-to-left).

5. **Level 2** is collected **left-to-right** again, and so on, alternating per level.

6. **Complete binary tree**: All levels must be fully represented; no node is skipped.

7. **Left-skewed tree** (every node only has a left child): Each level has exactly one node; the zigzag direction alternates per level, but since there is only one node per level the output per level is a single-element list regardless.

8. **Right-skewed tree** (every node only has a right child): Same as left-skewed — each level has one node.

9. **Unbalanced tree**: Levels with missing children on one side are still represented correctly; only the nodes that exist appear in the level's list.

10. **Multiple nodes at a level**: The reversal for odd levels must reverse the entire list of nodes at that level (not just pairs or partial reversal).

11. **The `TreeNode` class must be importable from the `solution` module** alongside `zigzag_level_order`.

## Example

Given the tree:
```
        1
       / \
      2   3
     / \ / \
    4  5 6  7
```

The zigzag level order traversal returns:
```
[[1], [3, 2], [4, 5, 6, 7]]
```

- Level 0: `[1]` (left-to-right)
- Level 1: `[3, 2]` (right-to-left, so 3 before 2)
- Level 2: `[4, 5, 6, 7]` (left-to-right)

## Additional Example

Given the tree:
```
    1
   / \
  2   3
 /     \
4       5
```

The zigzag level order traversal returns:
```
[[1], [3, 2], [4, 5]]
```

- Level 0: `[1]`
- Level 1: `[3, 2]` (right-to-left)
- Level 2: `[4, 5]` (left-to-right — 4 is left child of 2, 5 is right child of 3, so left-to-right order is 4 then 5)
