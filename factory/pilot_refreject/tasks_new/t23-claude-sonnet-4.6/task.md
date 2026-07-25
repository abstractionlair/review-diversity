# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected left-to-right, while nodes at odd-numbered levels are collected right-to-left.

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
- `root`: The root node of a binary tree, or `None` for an empty tree.

### Return Type
- A `list` of `list[int]`, where each inner list contains the node values at that level in the appropriate direction.

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.

2. **Single node**: A tree with only a root node returns `[[root.val]]`.

3. **Level 0 (root level)** — even level — is traversed **left-to-right**.

4. **Level 1** — odd level — is traversed **right-to-left**.

5. **Level 2** — even level — is traversed **left-to-right** again.

6. The pattern alternates for every subsequent level.

7. **Complete binary trees**: All nodes at every level must be included.

8. **Unbalanced/skewed trees**: A tree that is entirely left-skewed or right-skewed must still produce the correct zigzag output (one node per level, each in its own list; direction alternates but since there is only one node per level the values are the same regardless of direction).

9. **Trees with nodes having only one child**: Nodes with a single child (left only or right only) must be handled; missing children are simply absent from the output.

10. **Duplicate values**: Trees containing duplicate node values are handled correctly — all values appear in the output regardless of duplication.

11. **Large/deep trees**: The function must work correctly for trees with many levels (no artificial depth limit).

12. The result must contain **exactly one inner list per level**, ordered from the root level outward.

## Example

Given the tree:
```
        1
       / \
      2   3
     / \ / \
    4  5 6  7
```

Expected output: `[[1], [3, 2], [4, 5, 6, 7]]`

- Level 0: [1] (left-to-right)
- Level 1: [3, 2] (right-to-left)
- Level 2: [4, 5, 6, 7] (left-to-right)

## Another Example

Given the tree:
```
        1
       / \
      2   3
         / \
        4   5
```

Expected output: `[[1], [3, 2], [4, 5]]`

- Level 0: [1] (left-to-right)
- Level 1: [3, 2] (right-to-left)
- Level 2: [4, 5] (left-to-right, only children of node 3)
