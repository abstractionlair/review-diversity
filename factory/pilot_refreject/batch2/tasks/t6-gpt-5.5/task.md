# Task: Normalize a POSIX-style path string

Implement the following function in Python:

```python
def normalize_posix_path(path: str) -> str:
    ...
```

The function must return the canonical normalized form of a POSIX-style path using `/` as the separator.

## Behavioral requirements

- `path` must be a `str`.
  - If `path` is not a string, raise `TypeError`.
- The function must distinguish absolute paths from relative paths:
  - A path is absolute if and only if it starts with `/`.
  - Absolute normalized paths must start with `/`.
  - Relative normalized paths must not start with `/`.
- Empty input string `""` represents the current directory and must normalize to `"."`.
- One or more consecutive `/` characters are treated as a single separator.
  - For example, redundant slashes must not appear in the returned path.
- A component equal to `"."` must be ignored.
- A component equal to `".."` means “parent directory”:
  - In an absolute path, `".."` removes the previous normal component if one exists.
  - In an absolute path, attempts to go above root must be ignored.
  - In a relative path, `".."` removes the previous normal component if one exists.
  - In a relative path, a leading `".."` must be preserved.
  - In a relative path, if the previous unresolved component is also `".."`, another `".."` must be preserved rather than collapsed.
- Components other than exactly `"."` or `".."` must be treated as ordinary path components and preserved unchanged.
  - For example, `"..."`, `"..hidden"`, and `"file.name"` are ordinary components.
- Trailing slashes must be removed from the normalized result, except that the root path is exactly `"/"`.
- If an absolute path normalizes to no components, return `"/"`.
- If a relative path normalizes to no components, return `"."`.

## Examples

```python
normalize_posix_path("") == "."
normalize_posix_path("/a//./b/") == "/a/b"
normalize_posix_path("/../../a") == "/a"
normalize_posix_path("a/b/../c") == "a/c"
normalize_posix_path("../../a") == "../../a"
normalize_posix_path("a/..") == "."
```
