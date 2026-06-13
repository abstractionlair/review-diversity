# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level order traversal** of a binary tree. In zigzag traversal, odd-numbered levels (1st, 3rd, 5th, …) are collected left-to-right, and even-numbered levels (2nd, 4th, 6th, …) are collected right-to-left.

## Data Structure

Use the following `TreeNode` class (you must define it in your solution):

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

---

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.

2. **Single node**: A tree with only a root node returns `[[root.val]]`.

3. **Level 1 (root level) is left-to-right**: The root is always in the first inner list, collected left-to-right.

4. **Level 2 is right-to-left**: Children of the root are listed right-to-left.

5. **Level 3 is left-to-right**: Grandchildren are listed left-to-right.

6. **Alternation continues for all depths**: Odd levels (1, 3, 5, …) are left-to-right; even levels (2, 4, 6, …) are right-to-left.

7. **Missing children**: If a node has only a left child or only a right child, only the existing child appears in its level's list. The zigzag direction for that level is still applied.

8. **Skewed trees**: A tree that is entirely left-skewed or right-skewed must still alternate directions correctly level by level (even though each level has exactly one node, the direction rule still applies — a single-element list is the same forwards and backwards, but the implementation must still alternate correctly for deeper levels).

9. **Multiple nodes at a level**: When a level has multiple nodes, their values must appear in the correct zigzag order (not just the nodes processed in BFS order).

10. **All node values are integers** (may be negative, zero, or positive).

11. **No mutation**: The function must not modify the input tree.

---

## Example

Given the tree:
```
        3
       / \
      9   20
         /  \
        15    7
```

`zigzag_level_order(root)` should return:
```
[[3], [20, 9], [15, 7]]
```

- Level 1 (left-to-right): `[3]`
- Level 2 (right-to-left): `[20, 9]`
- Level 3 (left-to-right): `[15, 7]`
