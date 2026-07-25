# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level-order traversal** of a binary tree. In a zigzag traversal, nodes at even-numbered levels (0-indexed) are collected left-to-right, and nodes at odd-numbered levels are collected right-to-left.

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
- `root`: The root of a binary tree, or `None` for an empty tree.

### Return Type
- A `list` of `list[int]`, where each inner list contains the node values at that level in the appropriate direction.

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.

2. **Single node**: A tree with only a root node returns `[[root.val]]`.

3. **Level 0 (root level)**: Always collected **left-to-right** (since 0 is even).

4. **Level 1**: Collected **right-to-left** (since 1 is odd).

5. **Level 2**: Collected **left-to-right** (since 2 is even).

6. **General alternation**: Even-indexed levels go left-to-right; odd-indexed levels go right-to-left. The pattern strictly alternates starting with left-to-right at level 0.

7. **Unbalanced trees**: If a level has nodes only on one side (e.g., a left-skewed or right-skewed tree), those nodes are still included. Missing children simply do not contribute values.

8. **Complete binary trees**: All levels are filled; zigzag direction applies to each level regardless of fill.

9. **The original tree structure must not be modified** by the traversal.

10. **Each level's list contains only the values (integers) of nodes at that level**, in the order determined by the zigzag direction for that level.

11. **A node with only a left child or only a right child**: Both cases are handled correctly — only the present child's subtree appears in subsequent levels.

## Examples

### Example 1
```
Tree:
        3
       / \
      9   20
         /  \
        15   7

zigzag_level_order(root) == [[3], [20, 9], [15, 7]]
```

### Example 2
```
Tree:
    1
   / \
  2   3
 / \   \
4   5   6

zigzag_level_order(root) == [[1], [3, 2], [4, 5, 6]]
```

### Example 3
```
Tree:
  1
   \
    2
     \
      3

zigzag_level_order(root) == [[1], [2], [3]]
```

### Example 4 (deeper tree)
```
Tree:
         1
        / \
       2   3
      / \
     4   5

zigzag_level_order(root) == [[1], [3, 2], [4, 5]]
```
