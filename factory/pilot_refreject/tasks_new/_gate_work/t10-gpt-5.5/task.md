# Task: Normalize Unix-style paths

Implement the following function in `solution.py`:

```python
def normalize_unix_path(path: str) -> str:
    ...
```

Return type: `str`

The function must normalize a Unix-style path string using purely syntactic rules. It must not access the filesystem.

## Behavioral requirements

1. **Input validation**
   - If `path` is not a `str`, raise `TypeError`.

2. **Absolute vs. relative paths**
   - A path is absolute if it begins with `/`.
   - Otherwise, it is relative.
   - An absolute result must begin with exactly one `/`.
   - A relative result must not begin with `/`.

3. **Slash handling**
   - `/` is the only path separator.
   - Multiple consecutive slashes are treated as a single separator.
   - Trailing slashes are removed unless the normalized result is the root path `/`.
   - A path consisting only of one or more slashes normalizes to `/`.

4. **Empty relative path**
   - The empty string `""` normalizes to `"."`.

5. **Current-directory components**
   - Empty components and components exactly equal to `"."` are ignored.
   - If ignoring these components leaves an absolute path empty, return `/`.
   - If ignoring these components leaves a relative path empty, return `"."`.

6. **Parent-directory components**
   - A component exactly equal to `".."` means parent directory.
   - In an absolute path:
     - `".."` removes the previous ordinary component if one exists.
     - `".."` at the root has no effect; absolute paths cannot go above `/`.
   - In a relative path:
     - `".."` removes the previous ordinary component if one exists.
     - Leading `".."` components are preserved.
     - Excess `".."` components beyond removable ordinary components are preserved.
   - If resolving `".."` leaves a relative path empty, return `"."`.

7. **Ordinary components**
   - Any component other than `""`, `"."`, or `".."` is ordinary and must be preserved exactly.
   - For example, names such as `"..."`, `".hidden"`, and `"~"` are ordinary components.
