# Task: Canonicalize a Unix-style path string

Implement the following function in Python:

```python
def canonicalize_path(path: str) -> str:
    ...
```

## Purpose

Return the canonical, purely textual form of a Unix-style path. The function must not access the filesystem and must not resolve symbolic links, permissions, home directories, environment variables, or drive letters.

## Behavioral requirements

- `path` must be a `str`.
  - If `path` is not a string, raise `TypeError`.
- Path components are separated by the forward slash character `/`.
- Consecutive slashes are treated as a single separator.
- A path is absolute if and only if it begins with `/`.
  - Absolute results must begin with exactly one `/`.
  - Relative results must not begin with `/`.
- Empty components caused by repeated, leading, or trailing slashes are ignored.
- A component equal to `.` means "current directory" and is ignored.
- A component equal to `..` means "parent directory":
  - For absolute paths:
    - If there is a previous normal component, remove it.
    - If already at the root, ignore the `..`.
  - For relative paths:
    - If there is a previous normal component, remove it.
    - If there is no previous normal component, preserve the `..`.
    - If the previous preserved component is also `..`, preserve the new `..` as well.
- Components other than exactly `.` or exactly `..` are normal path components and must be preserved unchanged.
  - For example, `...`, `.hidden`, and `a..` are normal components.
- The canonical result must not contain repeated slashes.
- The canonical result must not end with a slash unless the result is the absolute root `/`.
- If an absolute path canonicalizes to no components, return `/`.
- If a relative path canonicalizes to no components, return `.`.
- The empty string is a relative path and must canonicalize to `.`.

## Examples

```python
canonicalize_path("") == "."
canonicalize_path("/") == "/"
canonicalize_path("/a//./b///c/") == "/a/b/c"
canonicalize_path("/../a/../../b") == "/b"
canonicalize_path("a/b/../c") == "a/c"
canonicalize_path("../../a") == "../../a"
canonicalize_path("../a/..") == ".."
canonicalize_path(".../.hidden/a..") == ".../.hidden/a.."
```
