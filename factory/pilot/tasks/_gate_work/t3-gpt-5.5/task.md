# Task: Compare version strings

Implement the following function in `solution.py`:

```python
def compare_versions(left: str, right: str) -> int:
    ...
```

Return `-1` if `left` has lower precedence than `right`, `1` if `left` has higher precedence than `right`, and `0` if they have equal precedence.

## Version format

A version string has this shape:

```text
CORE[-PRERELEASE][+BUILD]
```

- `CORE` is required.
- `PRERELEASE` is optional and follows a single `-`.
- `BUILD` metadata is optional and follows a single `+`.
- If both prerelease and build metadata are present, the `-PRERELEASE` part must come before the `+BUILD` part.

### CORE

- `CORE` is one or more dot-separated numeric identifiers.
- A numeric identifier contains only decimal digits `0` through `9`.
- Identifiers must not be empty.
- Leading zeroes are allowed.
- Examples of valid cores: `"1"`, `"1.0"`, `"01.002.3"`.

### PRERELEASE

- `PRERELEASE` is one or more dot-separated identifiers.
- Identifiers must not be empty.
- Each identifier may contain only ASCII letters, decimal digits, or hyphens: `A-Z`, `a-z`, `0-9`, `-`.
- An identifier made entirely of digits is treated as numeric for comparison.
- Leading zeroes in numeric prerelease identifiers are allowed.
- Examples of valid prerelease parts: `"alpha"`, `"alpha.1"`, `"rc-1.02"`.

### BUILD metadata

- `BUILD` is one or more dot-separated identifiers.
- Identifiers must not be empty.
- Each identifier may contain only ASCII letters, decimal digits, or hyphens: `A-Z`, `a-z`, `0-9`, `-`.
- Build metadata is ignored for precedence comparison.
- Examples of valid build parts: `"001"`, `"exp.sha-5114f85"`.

## Comparison rules

1. Compare `CORE` identifiers from left to right as integers.
2. If one core has fewer identifiers, treat missing trailing core identifiers as `0`.
   - For example, `"1"`, `"1.0"`, and `"1.0.0"` are equal.
3. If the cores differ, the version with the larger differing core integer has higher precedence.
4. If the cores are equal:
   - A version without a prerelease has higher precedence than the same core with a prerelease.
   - If neither version has a prerelease, they are equal, ignoring build metadata.
   - If both have prereleases, compare prerelease identifiers from left to right:
     - Two numeric identifiers compare as integers.
     - A numeric identifier has lower precedence than a non-numeric identifier.
     - Two non-numeric identifiers compare lexicographically by normal Python string ordering.
     - If all compared prerelease identifiers are equal but one prerelease has fewer identifiers, the shorter prerelease has lower precedence.
5. Build metadata never affects the returned result.

## Error behavior

- If either argument is not a `str`, raise `TypeError`.
- If either argument is not a valid version string according to the format above, raise `ValueError`.
- Invalid examples include:
  - the empty string
  - empty core identifiers such as `"1..0"` or `".1"`
  - an empty prerelease such as `"1.0-"`
  - empty prerelease identifiers such as `"1.0-alpha..1"`
  - an empty build part such as `"1.0+"`
  - empty build identifiers such as `"1.0+build..1"`
  - core identifiers containing non-digits such as `"1.a"`
  - prerelease or build identifiers containing characters outside ASCII letters, digits, and hyphens
  - multiple `+` separators
  - a `-` separator that appears after `+`
