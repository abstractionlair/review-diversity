# Task: Normalize POSIX-style paths

Implement the following function in Python:

```python
def normalize_posix_path(path: str) -> str:
    ...
```

Return type: `str`

## Description

`normalize_posix_path` must normalize a POSIX-style path string using `/` as the only path separator. The function should perform purely textual normalization; it must not access the filesystem and must not interpret symlinks, home directories, environment variables, or platform-specific path rules.

## Behavioral requirements

- If `path` is not a `str`, raise `TypeError`.
- An input path is absolute if and only if it starts with `/`.
- Consecutive slashes are treated as a single separator.
  - Example: `"a//b"` normalizes like `"a/b"`.
- A trailing slash is removed unless the normalized result is the absolute root path `"/"`.
  - Example: `"a/b/"` becomes `"a/b"`.
- Empty path components caused by leading, trailing, or repeated slashes are ignored.
- A `"."` component is ignored.
- A `".."` component means “parent directory” and is handled as follows:
  - In an absolute path, `".."` removes the previous normal component if one exists.
  - In an absolute path, `".."` at the root is ignored; normalization must never go above `/`.
  - In a relative path, `".."` removes the previous normal component if one exists.
  - In a relative path, if there is no previous normal component to remove, the `".."` component is preserved.
  - In a relative path, if the previous preserved component is also `".."`, another `".."` is preserved.
- Components other than `""`, `"."`, and `".."` are ordinary path components and must be preserved exactly.
  - For example, `"..."`, `"..hidden"`, and `"a.b"` are ordinary component names.
- If the normalized absolute path has no components, return `"/"`.
- If the normalized relative path has no components, return `"."`.
- The empty string `""` is a relative path with no components, so it must normalize to `"."`.

## Examples

```python
normalize_posix_path("") == "."
normalize_posix_path("/") == "/"
normalize_posix_path("a//b/./c/") == "a/b/c"
normalize_posix_path("/a/b/../../..") == "/"
normalize_posix_path("../a/./b/..") == "../a"
normalize_posix_path("a/../../b") == "../b"
```
