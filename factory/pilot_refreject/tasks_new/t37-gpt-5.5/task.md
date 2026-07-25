# Task: Expand a cron-style field

Implement the function:

```python
def expand_cron_field(
    field: str,
    min_value: int,
    max_value: int,
    names: dict[str, int] | None = None,
) -> list[int]:
```

The function parses one cron-style field and returns the selected integer values.

For example, with bounds `0` through `59`, the field `"*/15"` selects `[0, 15, 30, 45]`.

## Behavioral requirements

- `field` is a comma-separated string of items.
- The returned list must contain integers in ascending numeric order.
- Duplicate selected values must appear only once in the returned list.
- `min_value` and `max_value` define the inclusive allowed range.
- `min_value` must be less than or equal to `max_value`.

Each comma-separated item may be one of these forms:

1. Wildcard:
   - `"*"` selects every value from `min_value` through `max_value`, inclusive.

2. Single value:
   - `"5"` selects the single value `5`.
   - A single value must be within the inclusive bounds.

3. Inclusive range:
   - `"5-10"` selects every value from `5` through `10`, inclusive.
   - The range start and end must both be within bounds.
   - The range start must be less than or equal to the range end.

4. Stepped wildcard or range:
   - `"*/15"` selects every 15th value from `min_value` through `max_value`, starting at `min_value`.
   - `"10-20/5"` selects `10, 15, 20`.
   - The step must be a positive integer greater than zero.
   - A step may also be written after a single value, such as `"5/2"`; this still selects only `[5]` because there is no range to advance through.

Additional parsing rules:

- Decimal numeric tokens are base-10 unsigned integers.
- Whitespace around the whole field, around comma-separated items, and around `-` or `/` separators must be ignored.
  - For example, `" 1 , 3 - 4 / 1 "` is valid.
- Symbolic names are supported when `names` is provided.
  - Name matching is case-insensitive.
  - For example, if `names={"mon": 1, "fri": 5}`, then `"MON-Fri"` is equivalent to `"1-5"`.
  - Values produced by names must still be within `min_value` and `max_value`.

## Error behavior

Raise `TypeError` if:

- `field` is not a `str`.
- `min_value` or `max_value` is not an `int`.
- `min_value` or `max_value` is a `bool`.
- `names` is not `None` and is not a `dict`.
- Any key in `names` is not a `str`.
- Any value in `names` is not an `int`, or is a `bool`.

Raise `ValueError` if:

- `min_value > max_value`.
- `field` is empty or contains only whitespace.
- `field` contains an empty comma-separated item, such as `"1,,2"`, `",1"`, or `"1,"`.
- An item is malformed, such as having missing range endpoints, multiple `/` separators, or a non-integer step.
- A numeric value is outside the inclusive bounds.
- A name token is not present in `names`.
- A value from `names` is outside the inclusive bounds.
- A range start is greater than its range end.
- A step is less than or equal to zero.
