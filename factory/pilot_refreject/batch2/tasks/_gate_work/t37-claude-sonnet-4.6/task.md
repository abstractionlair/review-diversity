# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level-order traversal** of a binary tree. In zigzag traversal, nodes at even-depth levels (0, 2, 4, …) are collected left-to-right, while nodes at odd-depth levels (1, 3, 5, …) are collected right-to-left.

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

### Return Type
- A `list` of `list[int]`. Each inner list contains the node values for one level of the tree. The outer list is ordered from the root level down.

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.
2. **Single node**: A tree with only a root returns `[[root.val]]` (level 0 is left-to-right, so just `[val]`).
3. **Level direction**:
   - Level 0 (root): left-to-right.
   - Level 1: right-to-left.
   - Level 2: left-to-right.
   - And so on, alternating per level.
4. **Multiple levels**: The function must handle trees of arbitrary depth, correctly alternating direction at every level.
5. **Unbalanced trees**: Trees where some levels have nodes only on one side must still produce correct per-level lists (no `None` padding — only real node values are included).
6. **All values preserved**: Every node's value appears exactly once in the output, at the correct level and position.
7. **Left-to-right positional order before reversal**: At odd levels, the values should be the reverse of the natural left-to-right BFS order for that level (i.e., rightmost child first when reading from left to right in the tree).

## Example

Given the tree:
```
        1
       / \
      2   3
     / \   \
    4   5   6
```

- Level 0 (left→right): `[1]`
- Level 1 (right→left): `[3, 2]`
- Level 2 (left→right): `[4, 5, 6]`

Result: `[[1], [3, 2], [4, 5, 6]]`

## Another Example

Given a right-skewed tree:
```
1 → 2 → 3 → 4
```
(each node has only a right child)

- Level 0: `[1]`
- Level 1: `[2]`  (right-to-left of a single element)
- Level 2: `[3]`
- Level 3: `[4]`

Result: `[[1], [2], [3], [4]]`
