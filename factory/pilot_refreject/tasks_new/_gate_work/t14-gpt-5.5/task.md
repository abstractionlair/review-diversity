# Task: Normalize compact integer ranges

Implement the following function in Python:

```python
def normalize_int_ranges(spec: str) -> list[tuple[int, int]]:
    ...
```

The function parses a compact comma-separated string of integers and inclusive integer ranges, then returns a sorted, normalized list of inclusive ranges.

## Input format

`spec` is a string containing zero or more comma-separated items.

Each item may be either:

1. A single integer, such as:
   - `"5"`
   - `"-12"`

2. An inclusive range written with two dots, such as:
   - `"1..4"`
   - `"-5..-2"`

Integers consist of an optional leading minus sign followed by one or more decimal digits. A leading plus sign is not valid.

Whitespace is allowed:
- Around the whole input string.
- Around commas.
- Around the `..` range delimiter.

Whitespace is not allowed inside an integer itself, so strings like `"- 3"` or `"1 2"` are invalid.

## Return value

Return a `list[tuple[int, int]]`.

Each tuple is an inclusive range `(start, end)`.

The returned ranges must be:

- Sorted by `start`.
- Non-overlapping.
- Non-adjacent.

Overlapping and adjacent ranges must be merged. For example:
- `"1..3,3..5"` becomes `[(1, 5)]`
- `"1..3,4"` becomes `[(1, 4)]`
- `"10..20,12..15,21"` becomes `[(10, 21)]`

A single integer is treated as a range from itself to itself.

## Behavioral requirements

- If `spec` is not a string, raise `TypeError`.
- If `spec` is an empty string or contains only whitespace, return an empty list.
- If `spec` contains a comma-separated empty item, raise `ValueError`.
  - Examples: `",1"`, `"1,"`, and `"1,,2"` are invalid.
- If any item is not exactly a valid integer or valid inclusive range, raise `ValueError`.
  - Examples: `"1-3"`, `"a"`, `"1..x"`, `"+3"`, `"1 2"`, and `"- 3"` are invalid.
- If a range has a start greater than its end, raise `ValueError`.
  - Example: `"5..3"` is invalid.
- Negative integers must be supported.
- Duplicate values and fully contained ranges must be handled correctly by merging.
- Python's normal arbitrary-size integers may be used; no special overflow handling is required.
