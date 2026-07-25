# Task: Normalize Unix-style paths

Implement a function:

```python
def normalize_path(path: str) -> str:
    ...
```

The function must return the normalized form of a Unix-style path string using `/` as the path separator.

## Behavioral requirements

- `path` must be a `str`.
  - If `path` is not a string, raise `TypeError`.
- The returned value must be a `str`.
- A path is absolute if and only if it starts with `/`.
  - Absolute paths must return a normalized path that starts with `/`.
  - Relative paths must return a normalized path that does not start with `/`, unless the result is `"."`.
- Consecutive slashes are treated as a single separator.
  - For example, `"a//b"` normalizes like `"a/b"`.
- Components equal to `"."` are ignored.
- Components equal to `".."` are handled as follows:
  - If there is a previous normal component, remove that previous normal component.
  - If the path is absolute and there is no previous normal component to remove, ignore the `".."` because absolute paths cannot go above root.
  - If the path is relative and there is no previous normal component to remove, preserve the `".."` component.
  - If the previous preserved component is also `".."`, preserve the new `".."` component.
- Component names other than exactly `"."` or `".."` are normal names and must be preserved unchanged.
  - Examples of normal names include `"..."`, `".hidden"`, and `"..hidden"`.
- The result must not contain repeated slashes.
- The result must not contain trailing slashes, except for the root path `"/"`.
- If an absolute path normalizes to no components, return `"/"`.
- If a relative path normalizes to no components, return `"."`.
- The empty string `""` is a relative path and normalizes to `"."`.

## Examples

```python
normalize_path("/a//b/./c/") == "/a/b/c"
normalize_path("/a/b/../../..") == "/"
normalize_path("a/b/../c") == "a/c"
normalize_path("../a/../../b") == "../../b"
normalize_path("") == "."
```
