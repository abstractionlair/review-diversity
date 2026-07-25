# Task: Zigzag Level Order Traversal of a Binary Tree

## Overview

Implement a function that performs a **zigzag level-order traversal** of a binary tree. In a zigzag traversal, nodes at even-depth levels (0-indexed: root is depth 0) are collected **left-to-right**, while nodes at odd-depth levels are collected **right-to-left**.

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

## Description

Given the `root` of a binary tree, return a list of lists of integers, where each inner list contains the values of nodes at that depth level, ordered according to the zigzag rule:

- **Even depth (0, 2, 4, …):** left-to-right order.
- **Odd depth (1, 3, 5, …):** right-to-left order.

## Behavioral Requirements

1. **Empty tree:** If `root` is `None`, return an empty list `[]`.
2. **Single node:** A tree with only a root returns `[[root.val]]`.
3. **Level 0 (root)** is always left-to-right (a single element, so direction doesn't matter visually, but the rule still applies).
4. **Level 1** (children of root) is right-to-left.
5. **Level 2** (grandchildren) is left-to-right.
6. **Alternation continues** for all levels present in the tree.
7. **Unbalanced trees:** Levels where only some subtrees have nodes are handled correctly — missing children simply don't appear in the output for that level.
8. **All values are integers** (may be negative or zero).
9. **The function must return a `list[list[int]]`** — an outer list where each element is the list of node values at that depth, in zigzag order.
10. **A complete binary tree** with multiple levels must have each level correctly reversed or not according to its depth parity.
11. **A left-skewed tree** (every node only has a left child) must produce one element per level, each in its own list, all in left-to-right order (since each level has only one node, direction has no visible effect, but the implementation must not error).
12. **A right-skewed tree** (every node only has a right child) behaves the same as the left-skewed case for single-element levels.
13. **Negative and zero values** must be preserved exactly as-is in the output.

## Examples

### Example 1
```
Tree:
        3
       / \
      9  20
        /  \
       15   7
```
Expected output: `[[3], [20, 9], [15, 7]]`

- Level 0: `[3]` (left-to-right)
- Level 1: `[20, 9]` (right-to-left; children are 9 and 20, reversed → 20, 9)
- Level 2: `[15, 7]` (left-to-right; children of 20 are 15 and 7)

### Example 2
```
Tree:
    1
   / \
  2   3
 / \   \
4   5   6
```
Expected output: `[[1], [3, 2], [4, 5, 6]]`

- Level 0: `[1]`
- Level 1: `[3, 2]` (right-to-left)
- Level 2: `[4, 5, 6]` (left-to-right)

### Example 3
```
Tree: None
```
Expected output: `[]`
