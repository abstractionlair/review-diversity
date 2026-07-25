# Task: Canonicalize a Unix-style path string

Implement the following function in `solution.py`:

```python
def canonicalize_path(path: str) -> str:
    ...
```

Return type: `str`

## Description

Given a Unix-style path string, return its canonical normalized form using `/` as the separator. The function must be purely string-based: it must not access the filesystem, resolve symlinks, check whether files/directories exist, or use the current working directory.

A path is **absolute** if it begins with `/`; otherwise it is **relative**.

## Behavioral requirements

- If `path` is not a `str`, raise `TypeError`.
- Consecutive slashes are treated as a single separator.
  - Example: `"a//b"` canonicalizes like `"a/b"`.
- A component equal to `"."` means "current directory" and is removed.
- For absolute paths:
  - The result must begin with exactly one `/`.
  - A component equal to `".."` removes the previous normal component if one exists.
  - If there is no previous normal component, `".."` is ignored because an absolute path cannot go above root.
  - If the normalized absolute path has no components, return `"/"`.
- For relative paths:
  - The result must not begin with `/`.
  - A component equal to `".."` removes the previous normal component if one exists.
  - A `".."` component must be preserved if there is no previous normal component to remove, or if the previous preserved component is also `".."`.
  - If the normalized relative path has no components, return `"."`.
- An empty input string is a relative path and must return `"."`.
- A path containing only `"."`, slashes, or removable components must normalize according to the absolute/relative rules above.
- Component names other than `"."` and `".."` are treated as ordinary names and must be preserved exactly.

## Examples

```python
canonicalize_path("/usr//local/./bin/") == "/usr/local/bin"
canonicalize_path("/a/b/../../c") == "/c"
canonicalize_path("/../../a") == "/a"
canonicalize_path("a/b/../c") == "a/c"
canonicalize_path("../../a/../b") == "../../b"
canonicalize_path("a/..") == "."
canonicalize_path("/") == "/"
canonicalize_path("") == "."
```
