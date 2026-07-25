# Task: Normalize POSIX-style paths

Implement the following function in `solution.py`:

```python
def normalize_path(path: str) -> str:
    ...
```

Return type: `str`

The function must normalize a POSIX-style path string using purely lexical rules. It must not access the filesystem, resolve symlinks, inspect the current working directory, or use platform-specific path behavior.

## Behavioral requirements

- `path` must be a `str`.
  - If `path` is not a `str`, raise `TypeError`.
- A path is considered absolute if it starts with `/`; otherwise it is relative.
- Multiple consecutive slashes are treated as a single separator.
  - Example: `"/a//b"` normalizes to `"/a/b"`.
- Empty path segments caused by repeated slashes or leading/trailing slashes are ignored.
- A segment equal to `"."` is ignored.
- A segment equal to `".."` means parent-directory navigation:
  - For absolute paths:
    - It removes the previous normal segment if one exists.
    - If already at the root, it is ignored.
    - Example: `"/a/../b"` normalizes to `"/b"`.
    - Example: `"/../../a"` normalizes to `"/a"`.
  - For relative paths:
    - It removes the previous normal segment if one exists.
    - If there is no previous normal segment to remove, it is preserved as a leading `".."`.
    - If the previous preserved segment is also `".."`, another `".."` is preserved.
    - Example: `"a/../b"` normalizes to `"b"`.
    - Example: `"../../a"` normalizes to `"../../a"`.
    - Example: `"../a/.."` normalizes to `".."`.
- Segment names that merely contain dots but are not exactly `"."` or `".."` are normal segments.
  - Examples: `"..."`, `".hidden"`, and `"a..b"` must be preserved as normal names.
- The returned path must not contain repeated slashes, `"."` segments, or removable `".."` segments.
- The returned path must not have a trailing slash, except for the absolute root path `"/"`.
- If an absolute path normalizes to no segments, return `"/"`.
  - Examples: `"/"`, `"/."`, and `"/a/.."` all normalize to `"/"`.
- If a relative path normalizes to no segments, return `"."`.
  - Examples: `""`, `"."`, `"./"`, and `"a/.."` all normalize to `"."`.
