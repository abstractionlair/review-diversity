# Task: Canonicalize a POSIX-style path

Implement a function named `canonicalize_path` that normalizes a POSIX-style filesystem path using only string rules. The function must not consult the real filesystem.

## Function signature

```python
def canonicalize_path(path: str, cwd: str = "/") -> str:
```

Return type: `str`

## Behavioral requirements

1. `path` and `cwd` must both be strings.
   - If either argument is not a string, raise `TypeError`.

2. `cwd` must be an absolute POSIX-style path.
   - An absolute path starts with `"/"`.
   - If `cwd` is a string but is not absolute, raise `ValueError`.

3. If `path` is absolute, normalize `path` starting from the filesystem root and ignore `cwd`.

4. If `path` is relative, normalize it as if it were appended to the normalized `cwd`.

5. The empty string `""` is a valid relative `path` and behaves like `"."`, meaning it returns the normalized `cwd`.

6. Path normalization rules:
   - Split path components on `"/"`.
   - Ignore empty components caused by repeated slashes.
   - Ignore `"."` components.
   - A `".."` component removes the previous normal component, if one exists.
   - A `".."` component at the root has no effect; normalization must never go above root.

7. The returned path must:
   - Always be absolute.
   - Always start with `"/"`.
   - Not contain `"."`, `".."`, or empty components.
   - Not end with a trailing slash unless the result is exactly `"/"`.

## Examples

```python
canonicalize_path("/a//b/./c/") == "/a/b/c"
canonicalize_path("../x", "/a/b") == "/a/x"
canonicalize_path("../../x", "/a") == "/x"
canonicalize_path("", "/a/b/../c//") == "/a/c"
canonicalize_path("/tmp", "/ignored/cwd") == "/tmp"
```
