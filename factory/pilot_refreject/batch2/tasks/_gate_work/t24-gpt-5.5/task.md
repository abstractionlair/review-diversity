# Task: Unix-style path normalization

Implement the following function in Python:

```python
def simplify_path(path: str) -> str:
    ...
```

Return a lexically normalized Unix-style path string. The function must operate only on the string; it must not access the filesystem and must not try to resolve symbolic links.

## Behavioral requirements

- `path` must be a `str`.
  - If `path` is not a `str`, raise `TypeError`.
- `path` must not be empty.
  - If `path == ""`, raise `ValueError`.
- The slash character `/` is the only path separator.
- A path is absolute if and only if it starts with `/`.
  - Absolute results must start with `/`.
  - Relative results must not start with `/`.
- Consecutive slashes are treated as a single separator.
  - Example: `"/usr//local/"` normalizes to `"/usr/local"`.
- Empty components created by leading, trailing, or repeated slashes are ignored.
- A component equal to `"."` is ignored.
- A component equal to `".."` means “go to the parent directory”:
  - For absolute paths:
    - It removes the previous normal component when one exists.
    - If already at the root, it is ignored.
  - For relative paths:
    - It removes the previous normal component when one exists.
    - If there is no previous normal component, or the previous component is also `".."`, it is preserved in the result.
- Components such as `".config"`, `".."` with extra characters like `"..hidden"`, or `"..."` are ordinary names unless they are exactly `"."` or exactly `".."`.
- The normalized result must not contain a trailing slash unless the result is the root path `"/"`.
- If a relative path normalizes to no components, return `"."`.
  - Examples: `"."`, `"./"`, and `"a/.."` all normalize to `"."`.
- If an absolute path normalizes to no components, return `"/"`.
  - Examples: `"/"`, `"///"`, and `"/a/.."` all normalize to `"/"`.

## Return type

Return a `str`.
