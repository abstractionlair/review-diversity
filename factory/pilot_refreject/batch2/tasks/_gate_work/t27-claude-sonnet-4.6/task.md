# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level order traversal** of a binary tree. In a zigzag traversal, odd-numbered levels (1st, 3rd, 5th, …) are collected left-to-right, and even-numbered levels (2nd, 4th, 6th, …) are collected right-to-left.

## Data Structure

Use the provided `TreeNode` class to represent nodes in the binary tree:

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

### Return Type
- A `list` of `list[int]`, where each inner list contains the node values at that level in the appropriate traversal direction.

---

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.

2. **Single node**: A tree with only a root node returns `[[root.val]]`.

3. **Level numbering**: The root is at level 1 (odd → left-to-right). Level 2 is even (right-to-left). Level 3 is odd (left-to-right), and so on.

4. **Left-to-right levels** (odd levels: 1, 3, 5, …): Collect values in the order they appear from left child to right child at that level.

5. **Right-to-left levels** (even levels: 2, 4, 6, …): Collect values in the order they appear from right child to left child at that level.

6. **Complete binary tree**: Works correctly for a perfectly balanced/complete tree of any depth.

7. **Left-skewed tree**: A tree where every node only has a left child is traversed correctly — each level has exactly one node, and direction alternates per level.

8. **Right-skewed tree**: A tree where every node only has a right child is traversed correctly — each level has exactly one node, and direction alternates per level.

9. **Unbalanced tree**: Trees where left and right subtrees have different depths are handled correctly; missing children do not affect the ordering of existing nodes at a level.

10. **Large values and negative values**: Node values may be any integer (including negative numbers and zero). The function must return them unchanged.

11. **Multiple nodes at a level**: When a level contains more than one node, the zigzag direction applies to ALL nodes at that level collectively (not per-subtree).

---

## Example

Given the tree:
```
        1
       / \
      2   3
     / \ / \
    4  5 6  7
```

- Level 1 (odd, L→R): `[1]`
- Level 2 (even, R→L): `[3, 2]`
- Level 3 (odd, L→R): `[4, 5, 6, 7]`

Result: `[[1], [3, 2], [4, 5, 6, 7]]`
