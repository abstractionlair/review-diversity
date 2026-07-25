# Task: Normalize a Unix-style path string

Implement the following function in Python:

```python
def normalize_path(path: str) -> str:
    ...
```

## Purpose

Return a canonical normalized form of a Unix-style filesystem path string, using only string processing. The function must not inspect the real filesystem.

A path is made of components separated by the forward slash character `/`.

## Behavioral requirements

- `path` must be a `str`.
  - If `path` is not a `str`, raise `TypeError`.
- The function must support both absolute and relative paths.
  - A path is absolute if it starts with `/`.
  - A path is relative otherwise.
- Consecutive slashes must be treated as a single separator.
  - Example: `"/a//b///c"` normalizes to `"/a/b/c"`.
- Empty path components caused by leading, trailing, or repeated slashes must be ignored during normalization.
- A component equal to `"."` means "current directory" and must be removed.
- A component equal to `".."` means "parent directory" and must be resolved as follows:
  - For an absolute path, `".."` removes the previous normal component if one exists.
  - For an absolute path at the root with no previous normal component, `".."` is ignored; an absolute path must never normalize to a path above `/`.
  - For a relative path, `".."` removes the previous normal component if one exists.
  - For a relative path with no previous normal component, or whose previous component is also `".."`, `".."` must be preserved.
- Only the exact components `"."` and `".."` have special meaning.
  - Components such as `"..."`, `" . "`, or `".."` with extra characters must be treated as normal path components.
- The returned path must not contain repeated slashes, `"."` components, or resolvable `".."` components.
- The returned path must not end with a trailing slash unless the result is the root path `"/"`.
- If an absolute path normalizes to no components, return `"/"`.
  - Examples: `"/"`, `"////"`, and `"/a/.."` all normalize to `"/"`.
- If a relative path normalizes to no components, return `"."`.
  - Examples: `""`, `"."`, `"a/.."`, and `"././"` all normalize to `"."`.

## Return type

Return a `str`.
