# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level-order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected left-to-right, while nodes at odd-numbered levels are collected right-to-left.

## Data Structure

You will work with a simple `TreeNode` class:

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
- `root`: The root of the binary tree, or `None` for an empty tree.

### Return Type
- A `list` of `list[int]`, where each inner list contains the node values at that level in the appropriate direction.

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.

2. **Single node**: A tree with only a root node returns `[[root.val]]` (level 0, left-to-right).

3. **Level direction**:
   - Level 0 (root level): left-to-right.
   - Level 1: right-to-left.
   - Level 2: left-to-right.
   - In general, even levels go left-to-right; odd levels go right-to-left.

4. **Complete traversal**: Every node in the tree must appear in exactly one level list, regardless of tree shape (complete, skewed/linear, etc.).

5. **Skewed trees**: A left-skewed or right-skewed tree (like a linked list) must be handled correctly. Each node appears on its own level. The direction alternates starting left-to-right at level 0.

6. **Multiple nodes per level**: When a level has multiple nodes, the values must appear in the correct directional order (not just reversed arbitrarily — they must reflect the actual left-to-right position in the tree, then reversed for odd levels).

7. **Asymmetric trees**: Trees where some levels have nodes only on the left or only on the right subtree must still produce correct per-level lists.

8. **Return value structure**: The return value is always a list of lists. Each inner list contains only the integer values of the nodes at that level (not `TreeNode` objects).

9. **Deep trees**: The function must correctly handle trees with 5 or more levels.

## Example

Given the tree:
```
        1
       / \
      2   3
     / \   \
    4   5   6
```

The zigzag traversal returns:
```
[[1], [3, 2], [4, 5, 6]]
```

- Level 0: `[1]` (left-to-right)
- Level 1: `[3, 2]` (right-to-left: 3 is right child, 2 is left child)
- Level 2: `[4, 5, 6]` (left-to-right)
