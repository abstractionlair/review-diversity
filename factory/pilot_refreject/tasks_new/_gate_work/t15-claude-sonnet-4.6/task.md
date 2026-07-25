# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level order traversal** of a binary tree. In zigzag traversal, odd-numbered levels (1st, 3rd, 5th, …) are collected left-to-right, and even-numbered levels (2nd, 4th, 6th, …) are collected right-to-left.

## Data Structure

Use the following `TreeNode` class (you must define it in `solution.py`):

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
```

### Parameters
- `root` — the root of a binary tree, or `None` for an empty tree.

### Return Value
- A `list` of `list[int]`, where each inner list contains the node values at that level in the appropriate direction.
- Returns an empty list `[]` when `root` is `None`.

---

## Behavioral Requirements

1. **Empty tree**: if `root` is `None`, return `[]`.

2. **Single node**: a tree with only a root returns `[[root.val]]`.

3. **Level direction**:
   - Level 1 (the root level) is traversed **left-to-right**.
   - Level 2 is traversed **right-to-left**.
   - Level 3 is traversed **left-to-right**.
   - The direction alternates with every level.

4. **Left-only tree**: a tree where every node only has a left child must still produce correct per-level lists.

5. **Right-only tree**: a tree where every node only has a right child must still produce correct per-level lists.

6. **Complete binary tree**: a fully balanced/complete tree must return all levels with correct values and correct direction per level.

7. **Unbalanced tree**: a tree that is deeper on one side than the other must still produce every level correctly.

8. **Nodes with one child**: a node may have only a left child or only a right child; missing children do not appear in the output.

9. **Duplicate values**: nodes may hold duplicate integer values; duplicates are preserved and appear in the output in the correct traversal order.

10. **Negative values**: node values may be negative integers; they are treated identically to positive integers.

11. **Large values**: node values may be any integer (including large positive or large negative integers).

12. **The returned structure** is always a list of lists; the outer list is never `None`.

---

## Examples

### Example 1
```
Tree:
        3
       / \
      9   20
         /  \
        15    7

zigzag_level_order(root) → [[3], [20, 9], [15, 7]]
```

### Example 2
```
Tree:
    1
   / \
  2   3
 / \ / \
4  5 6  7

zigzag_level_order(root) → [[1], [3, 2], [4, 5, 6, 7]]
```

### Example 3
```
Single node tree with value 42:
zigzag_level_order(root) → [[42]]
```

### Example 4
```
Empty tree:
zigzag_level_order(None) → []
```
