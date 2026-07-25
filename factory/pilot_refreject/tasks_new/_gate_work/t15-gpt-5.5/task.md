# Task: Normalize a Unix-style path

Implement the following function:

```python
def normalize_path(path: str) -> str:
    ...
```

Return type: `str`

## Behavioral requirements

- `path` must be a string. If it is not a string, raise `TypeError`.
- Paths use `/` as the only separator.
- A path is **absolute** if it starts with `/`; otherwise it is **relative**.
- Empty path input `""` represents the current directory and must return `"."`.
- Ignore empty path components caused by repeated slashes or trailing slashes.
  - Example: `"a//b/"` normalizes to `"a/b"`.
- Ignore `"."` components.
  - Example: `"./a/./b"` normalizes to `"a/b"`.
- Handle `".."` components as parent-directory references:
  - In an absolute path, `".."` at or above the root is ignored.
    - Example: `"/../../a"` normalizes to `"/a"`.
  - In a relative path, `".."` removes the previous normal component when possible.
    - Example: `"a/b/.."` normalizes to `"a"`.
  - In a relative path, unresolved leading `".."` components must be preserved.
    - Example: `"../a"` normalizes to `"../a"`.
    - Example: `"a/../../b"` normalizes to `"../b"`.
- If an absolute path has no remaining components after normalization, return `"/"`.
- If a relative path has no remaining components after normalization, return `"."`.
- Component names are case-sensitive and must otherwise be preserved exactly. Do not perform tilde expansion, environment-variable expansion, lowercasing, or any other transformation.
