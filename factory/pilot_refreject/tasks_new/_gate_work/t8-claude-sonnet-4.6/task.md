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

### Parameters
- `root`: The root node of a binary tree, or `None` for an empty tree.

### Return Value
- A `list` of `list[int]`, where each inner list contains the node values at that level in the appropriate direction.

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.

2. **Single node**: A tree with only a root node returns `[[root.val]]`. The root is at level 0 (even), so it is collected left-to-right (trivially, just the one value).

3. **Level 0 (even)** — left-to-right: The root level is always returned in left-to-right order.

4. **Level 1 (odd)** — right-to-left: The second level's values are reversed (rightmost child first).

5. **Level 2 (even)** — left-to-right: The third level's values are in normal left-to-right order.

6. **Alternating continues for all depths**: The zigzag pattern continues for every level of the tree, no matter how deep.

7. **Unbalanced trees**: When some nodes at a level are missing children, only the existing children appear in that level's list, but the zigzag direction still applies based on level index.

8. **Left-only or right-only children**: A node with only a left child or only a right child is handled correctly; the missing child does not contribute any value.

9. **Duplicate values**: Nodes may contain duplicate integer values; all values are included and ordering within a level follows the zigzag rule regardless of value.

10. **Negative values and zero**: Node values may be negative integers or zero; these are treated the same as any other integer.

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

- Level 0 (even, L→R): `[1]`
- Level 1 (odd, R→L): `[3, 2]`
- Level 2 (even, L→R): `[4, 5, 6]`
