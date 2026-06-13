# Task: Normalize a Unix-style path

Implement the following function in `solution.py`:

```python
def normalize_path(path: str) -> str:
    ...
```

Return type: `str`

## Description

`normalize_path` must simplify a Unix-style file path string without consulting the filesystem. It should process path components separated by forward slashes (`"/"`) and return the canonical textual form of the path.

The function must support both absolute paths, which begin with `"/"`, and relative paths, which do not.

## Behavioral requirements

1. If `path` is not a `str`, raise `TypeError`.

2. An absolute input path is any string whose first character is `"/"`.
   - The normalized result for an absolute path must begin with `"/"`.

3. A relative input path is any string that does not begin with `"/"`.
   - The normalized result for a relative path must not begin with `"/"` unless the original path did.

4. Multiple consecutive slashes must be treated the same as a single slash.
   - Example: `"/a//b"` normalizes to `"/a/b"`.

5. Empty components caused by leading, trailing, or repeated slashes must be ignored.

6. A component equal to `"."` must be ignored.

7. A component equal to `".."` means “go to the parent directory”:
   - If there is a previous normal component available, remove that previous component.
   - For absolute paths, `".."` at or above the root directory must be ignored.
   - For relative paths, `".."` that cannot cancel a previous normal component must be preserved.

8. Components other than exactly `"."` or exactly `".."` are normal path components and must be preserved verbatim.
   - For example, `"..hidden"` and `"..."` are normal components.

9. The normalized result must not contain repeated slashes.

10. The normalized result must not end with a trailing slash, except that the root path is exactly `"/"`.

11. If an absolute path normalizes to no components, return `"/"`.

12. If a relative path normalizes to no components, return `"."`.
   - This includes the empty string `""`.
