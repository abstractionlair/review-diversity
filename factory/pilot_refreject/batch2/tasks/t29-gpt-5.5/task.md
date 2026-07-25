# Task: Normalize a POSIX-style path string

Implement the following function:

```python
def normalize_posix_path(path: str) -> str:
    ...
```

Return a normalized POSIX-style path string using only string processing. The function must not inspect the real filesystem and must not expand user directories, environment variables, symlinks, or platform-specific path rules.

## Behavioral requirements

- `path` must be a `str`.
  - If `path` is not a string, raise `TypeError`.
- Components are separated by the forward slash character `/`.
- A path is absolute if and only if it starts with `/`.
  - Absolute normalized paths must start with exactly one `/`.
  - Relative normalized paths must not start with `/` unless the original path is absolute.
- Empty components are ignored.
  - This collapses repeated slashes such as `a//b` to `a/b`.
  - A trailing slash is removed unless the result is the absolute root `/`.
- A component equal to exactly `.` is ignored.
- A component equal to exactly `..` means “parent directory”:
  - If there is a previous normal component available, remove that previous component.
  - For an absolute path, `..` at the root is ignored; the result must never go above `/`.
  - For a relative path, leading `..` components, or `..` components that would go above the starting directory, must be preserved.
- Components other than exactly `.` or exactly `..` are ordinary path components, even if they contain dots, such as `...` or `..x`.
- If a relative path normalizes to no components, return `"."`.
- If an absolute path normalizes to no components, return `"/"`.

## Examples

```python
normalize_posix_path("") == "."
normalize_posix_path("a//./b///") == "a/b"
normalize_posix_path("/a/b/../c/.") == "/a/c"
normalize_posix_path("/../../a") == "/a"
normalize_posix_path("a/../../b") == "../b"
normalize_posix_path("../../a") == "../../a"
```
