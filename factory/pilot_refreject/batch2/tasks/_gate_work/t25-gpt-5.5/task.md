# Task: Lexically normalize Unix-style paths

Implement the following function in `solution.py`:

```python
def normalize_unix_path(path: str) -> str:
    ...
```

Return type: `str`

## Description

`normalize_unix_path` must normalize a Unix-style path string using purely lexical rules. It must not inspect the filesystem and must not depend on the current working directory.

A path is made of components separated by the slash character `/`.

## Behavioral requirements

1. If `path` is not a `str`, raise `TypeError`.
2. Treat one or more consecutive `/` characters as a single separator.
3. A path is absolute if and only if it begins with `/`.
4. Components equal to `.` are ignored.
5. Components equal to `..` are handled as follows:
   - In an absolute path, `..` removes the previous normal component if one exists; if already at the root, it is ignored.
   - In a relative path, `..` removes the previous normal component if one exists.
   - In a relative path, if there is no previous normal component to remove, the `..` component is preserved.
   - In a relative path, preserved leading `..` components cannot be removed by later `..` components.
6. Components other than exactly `.` or exactly `..` are normal components, including names such as `...`, `.hidden`, and `a.b`.
7. The returned path must not contain duplicate separators.
8. The returned path must not end with `/`, except for the absolute root path `/`.
9. If an absolute path normalizes to no components, return `/`.
10. If a relative path normalizes to no components, return `.`.
11. The empty string is a relative path and therefore normalizes to `.`.
