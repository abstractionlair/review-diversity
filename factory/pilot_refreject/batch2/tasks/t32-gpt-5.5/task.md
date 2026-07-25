# Task: Normalize a POSIX-style path string

Implement the following function:

```python
def normalize_posix_path(path: str) -> str:
    ...
```

The function must normalize a POSIX-style path string using purely textual rules. It must not inspect the filesystem, resolve symbolic links, or depend on the operating system running the code.

## Behavioral requirements

- `path` must be a `str`.
  - If `path` is not a `str`, raise `TypeError`.
- `path` must not be the empty string.
  - If `path == ""`, raise `ValueError`.
- A path is absolute if and only if it starts with `/`.
  - Absolute normalized paths must start with exactly one `/`.
  - Multiple leading slashes are treated the same as a single leading slash.
- A path is relative if it does not start with `/`.
  - Relative normalized paths must not start with `/` unless the result is exactly `/`, which only happens for absolute paths.
- Consecutive slashes anywhere in the input are treated as a single separator.
- A trailing slash must be removed from the normalized result, except when the result is the absolute root `/`.
- Empty path components caused by repeated slashes must be ignored.
- A `.` component means "current directory" and must be ignored.
- A `..` component means "parent directory":
  - For absolute paths, `..` removes the previous normal component if one exists.
  - For absolute paths, `..` at the root has no effect.
  - For relative paths, `..` removes the previous normal component if one exists.
  - For relative paths, leading `..` components must be preserved.
  - For relative paths, a `..` component following a preserved `..` component must also be preserved.
- Component names other than exactly `.` or exactly `..` are normal names and must be preserved unchanged. For example, `...`, `.hidden`, and `..hidden` are not special.
- If all components of a relative path are removed or ignored, return `"."`.
- If all components of an absolute path are removed or ignored, return `"/"`.

## Examples

```python
normalize_posix_path("a//b/./c/") == "a/b/c"
normalize_posix_path("/a/../..") == "/"
normalize_posix_path("../a/../../b") == "../../b"
normalize_posix_path("./a/..") == "."
normalize_posix_path("//foo//bar/") == "/foo/bar"
```
