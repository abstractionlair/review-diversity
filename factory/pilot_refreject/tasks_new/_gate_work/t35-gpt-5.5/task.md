# Task: Normalize a Unix-style path string

Implement the following function in `solution.py`:

```python
def normalize_path(path: str) -> str:
    ...
```

Return type: `str`

## Description

Normalize a Unix-style path string using purely lexical rules. The function must not inspect the filesystem, resolve symlinks, or require that any path component exists.

Path components are separated by the forward slash character `/`.

## Behavioral requirements

1. If `path` is not a `str`, raise `TypeError`.
2. The empty string `""` represents an empty relative path and must normalize to `"."`.
3. A path beginning with `/` is absolute. A path not beginning with `/` is relative.
4. Multiple consecutive slashes must be treated as a single separator.
5. Trailing slashes must not appear in the result, except when the result is the absolute root path `"/"`.
6. Empty components caused by repeated, leading, or trailing slashes must be ignored.
7. A component exactly equal to `"."` must be ignored.
8. A component exactly equal to `".."` means “go to the parent directory”:
   - In an absolute path, `".."` removes the previous normal component if there is one.
   - In an absolute path, `".."` at the root has no effect; the result must never go above `"/"`.
   - In a relative path, `".."` removes the previous normal component if there is one.
   - In a relative path, leading or excess `".."` components that cannot remove a previous normal component must be preserved.
9. If a relative path normalizes to no components, return `"."`.
10. If an absolute path normalizes to no components, return `"/"`.
11. Only the exact component names `"."` and `".."` have special meaning. Other component names, such as `"..."`, `"..hidden"`, or `"file.name"`, must be treated as ordinary names.

## Examples

```python
normalize_path("") == "."
normalize_path("/") == "/"
normalize_path("/usr//local/bin/") == "/usr/local/bin"
normalize_path("a/./b/.") == "a/b"
normalize_path("a/b/../c") == "a/c"
normalize_path("../a/../../b") == "../../b"
normalize_path("/../a/../../b") == "/b"
```
