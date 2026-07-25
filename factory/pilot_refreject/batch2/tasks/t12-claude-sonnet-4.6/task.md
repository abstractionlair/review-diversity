# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level-order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected **left-to-right**, while nodes at odd-numbered levels are collected **right-to-left**.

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
- A `list` of `list[int]`, where each inner list contains the node values at that level in zigzag order.

---

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.

2. **Single node**: A tree with only a root node returns `[[root.val]]`.

3. **Level 0 (root level)** is collected **left-to-right** (i.e., just the root value).

4. **Level 1** is collected **right-to-left** (reversed compared to the natural BFS order).

5. **Level 2** is collected **left-to-right** (same as natural BFS order).

6. **General rule**: Even-indexed levels (0, 2, 4, …) are left-to-right; odd-indexed levels (1, 3, 5, …) are right-to-left.

7. **Complete binary trees**: All levels are fully populated; the traversal must correctly reverse odd levels.

8. **Unbalanced / skewed trees**: A tree where all nodes are only left children (or only right children) must still produce one node per level, each in its own inner list.

9. **Nodes with only one child**: If a node has only a left child or only a right child, only the existing child appears in that level's result.

10. **Multiple nodes at a level**: The reversal applies to the entire collection of nodes at that level — nodes are gathered in natural BFS order first, then the odd-level lists are reversed before being added to the result.

11. **Node values may be negative or zero**: The function must handle any integer values without special-casing.

12. **The function must not mutate the input tree.**

---

## Examples

### Example 1 — Three-level complete tree
```
        1
       / \
      2   3
     / \ / \
    4  5 6  7
```
- Level 0: [1]        (left-to-right)
- Level 1: [3, 2]     (right-to-left)
- Level 2: [4, 5, 6, 7] (left-to-right)

Result: `[[1], [3, 2], [4, 5, 6, 7]]`

### Example 2 — Two levels
```
    1
   / \
  2   3
```
Result: `[[1], [3, 2]]`

### Example 3 — Left-skewed tree (root → left → left)
```
1 → 2 → 3
```
- Level 0: [1]
- Level 1: [2]   (right-to-left, but only one node)
- Level 2: [3]   (left-to-right, but only one node)

Result: `[[1], [2], [3]]`
