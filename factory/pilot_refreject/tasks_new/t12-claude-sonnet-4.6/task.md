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
- `root`: The root node of the binary tree, or `None` for an empty tree.

### Return Type
- A `list` of `list[int]`, where each inner list contains the node values at that level in the appropriate direction.

---

## Behavioral Requirements

1. **Empty tree**: If `root` is `None`, return an empty list `[]`.

2. **Single node**: A tree with only the root returns `[[root.val]]`. The root is at level 0 (left-to-right), so the single element list is just `[root.val]`.

3. **Level 0 (root level)** is collected **left-to-right**.

4. **Level 1** is collected **right-to-left**.

5. **Level 2** is collected **left-to-right**.

6. The direction **alternates** at every level: even levels → left-to-right; odd levels → right-to-left.

7. **Missing children**: If a node has only one child, the other is simply absent — there are no placeholder `None` values in the output lists.

8. **Complete binary tree**: All levels are fully populated; the traversal still follows the zigzag rule.

9. **Left-skewed tree** (each node has only a left child): Each level has exactly one node; even-level nodes appear normally, odd-level nodes also appear as single-element lists (direction doesn't change the value for a single element).

10. **Right-skewed tree** (each node has only a right child): Same as left-skewed — single-element lists at each level.

11. **Deeper trees**: The zigzag pattern continues correctly for trees with 4 or more levels.

12. **Duplicate values**: Nodes may have duplicate integer values; all occurrences must appear in the output in the correct positional order for their level's direction.

---

## Example

```
        1
       / \
      2   3
     / \ / \
    4  5 6  7
```

Expected output: `[[1], [3, 2], [4, 5, 6, 7]]`

- Level 0: left-to-right → `[1]`
- Level 1: right-to-left → `[3, 2]`
- Level 2: left-to-right → `[4, 5, 6, 7]`

---

## Error Behavior

- The function does not need to validate node values (they will always be integers).
- The function only needs to handle `None` as the root gracefully (return `[]`).
