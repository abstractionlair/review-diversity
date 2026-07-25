# Task: Zigzag Level-Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level-order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected left-to-right, and nodes at odd-numbered levels are collected right-to-left.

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

### Parameters
- `root`: The root of a binary tree, or `None` for an empty tree.

### Return Type
- A `list` of `list[int]`, where each inner list contains the node values at that level in the appropriate direction.

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.

2. **Single node**: A tree with only a root node returns `[[root.val]]`.

3. **Level 0 (root level)** is collected **left-to-right**.

4. **Level 1** is collected **right-to-left**.

5. **Level 2** is collected **left-to-right**.

6. **Alternating pattern continues**: even levels → left-to-right; odd levels → right-to-left.

7. **Complete binary tree**: All levels are fully populated; traversal must handle all nodes correctly.

8. **Unbalanced/skewed tree**: A tree that is entirely left-skewed or right-skewed must still produce correct per-level lists (each level has exactly one node, and direction still alternates).

9. **The output list must have exactly one inner list per level** of the tree (i.e., its length equals the height of the tree).

10. **Nodes at the same level must appear in the correct directional order** — not merely reversed after the fact inconsistently. Specifically, if a level has nodes with values `[a, b, c]` in left-to-right order, a right-to-left level must return `[c, b, a]`.

11. **Mixed tree** (some nodes have one child, some have two): traversal must correctly gather only the existing children at each level.

## Example

Given the tree:
```
        1
       / \
      2   3
     / \   \
    4   5   6
```

Expected output: `[[1], [3, 2], [4, 5, 6]]`

- Level 0: `[1]` (left-to-right)
- Level 1: `[3, 2]` (right-to-left, so 3 before 2)
- Level 2: `[4, 5, 6]` (left-to-right)
