# Task: Normalize a POSIX-style path string

Implement the following function in Python:

```python
def simplify_path(path: str) -> str:
    ...
```

Return type: `str`

## Description

Normalize a POSIX-style path string by interpreting path separators, current-directory markers, and parent-directory markers. This function is purely string-based: it must not inspect the real filesystem, expand `~`, resolve symlinks, or depend on the operating system.

## Behavioral requirements

- `path` must be a string.
  - If `path` is not a `str`, raise `TypeError`.
- A path is considered absolute if it begins with `/`.
  - Absolute normalized paths must begin with exactly one `/`.
  - Absolute paths must never go above the root directory.
- A path is considered relative if it does not begin with `/`.
  - Relative normalized paths must not begin with `/`.
- Consecutive slashes are treated as a single separator.
  - For example, `a//b` is equivalent to `a/b`.
- Components equal to `.` or empty components are ignored.
  - Empty components occur because of repeated, leading, or trailing slashes.
- Components equal to `..` mean “parent directory”.
  - For absolute paths, `..` removes the previous normal component if one exists; otherwise it is ignored at the root.
  - For relative paths, `..` removes the previous normal component if one exists.
  - For relative paths, if there is no previous normal component to remove, the `..` component must be preserved.
  - For relative paths, a preserved leading `..` must not be removed by a later normal component.
- Components that merely contain dots, such as `...`, `.hidden`, or `a..b`, are ordinary path names and must not be treated specially.
- Trailing slashes are removed from the normalized result except for the absolute root path `/`.
- If the normalized relative path has no components, return `"."`.
- If the normalized absolute path has no components, return `"/"`.

## Examples

```python
simplify_path("/a//b/./c/") == "/a/b/c"
simplify_path("/a/../../b") == "/b"
simplify_path("a/b/../c") == "a/c"
simplify_path("../../a") == "../../a"
simplify_path("") == "."
```
