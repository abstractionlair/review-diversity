# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected left-to-right, while nodes at odd-numbered levels are collected right-to-left.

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

### Parameters
- `root`: The root node of a binary tree, or `None` for an empty tree.

### Return Value
- A `list` of `list[int]`, where each inner list contains the node values at that level in the appropriate order (left-to-right for even levels, right-to-left for odd levels).

---

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.

2. **Single node**: A tree with only a root node returns `[[root.val]]` (level 0 is even, so left-to-right — a single element either way).

3. **Even levels (0, 2, 4, …) are left-to-right**: Nodes at these levels appear in the order they are encountered from left child to right child.

4. **Odd levels (1, 3, 5, …) are right-to-left**: Nodes at these levels appear in the order they are encountered from right child to left child.

5. **Unbalanced trees**: If a level has nodes only on one side (e.g., a tree that is a straight left-spine or right-spine), those nodes must still appear in the correct zigzag order for their level.

6. **Nodes with one child**: A parent that has only a left child or only a right child must still contribute that single child to the next level's list (reversed if that level is odd).

7. **Multiple levels**: For a complete or near-complete binary tree with many levels, the alternating direction must be applied consistently at every level.

8. **Duplicate values**: Trees containing duplicate node values are handled correctly — the output reflects positions, not unique values.

9. **Level indices are 0-based**: The root is at level 0 (left-to-right). Its children are at level 1 (right-to-left). Their children are at level 2 (left-to-right), and so on.

10. **Return type**: The function always returns a `list` of `list[int]` (never `None`, never a flat list).

---

## Examples

### Example 1
```
    3
   / \
  9  20
    /  \
   15   7
```
- Level 0: [3]         (left-to-right)
- Level 1: [20, 9]     (right-to-left)
- Level 2: [15, 7]     (left-to-right)

Result: `[[3], [20, 9], [15, 7]]`

### Example 2
```
    1
   / \
  2   3
 / \   \
4   5   6
```
- Level 0: [1]         (left-to-right)
- Level 1: [3, 2]      (right-to-left)
- Level 2: [4, 5, 6]   (left-to-right)

Result: `[[1], [3, 2], [4, 5, 6]]`

### Example 3 — Single node
```
    42
```
Result: `[[42]]`

### Example 4 — Right spine
```
1 -> 2 -> 3 -> 4  (each node's right child is the next)
```
- Level 0: [1]   (left-to-right)
- Level 1: [2]   (right-to-left, only one element)
- Level 2: [3]   (left-to-right)
- Level 3: [4]   (right-to-left)

Result: `[[1], [2], [3], [4]]`
