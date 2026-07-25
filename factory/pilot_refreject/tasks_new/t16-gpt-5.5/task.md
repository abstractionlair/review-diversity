# Task: IPv4 CIDR containment

Implement the function:

```python
def cidr_contains(cidr: str, ip: str) -> bool:
    ...
```

The function determines whether an IPv4 address is contained in an IPv4 CIDR block.

## Behavioral requirements

- Both `cidr` and `ip` must be strings. If either argument is not a string, raise `TypeError`.
- `ip` must be a strict dotted-decimal IPv4 address:
  - exactly four octets separated by `.` characters,
  - each octet must be nonempty,
  - each octet must contain only ASCII digits `0` through `9`,
  - each octet's numeric value must be from `0` to `255`, inclusive,
  - multi-character octets must not start with `0`.
- `cidr` must have the exact form `<ipv4>/<prefix>`:
  - exactly one `/` separator,
  - the IPv4 part follows the same strict rules as `ip`,
  - the prefix part must contain only ASCII digits,
  - the prefix numeric value must be from `0` to `32`, inclusive,
  - a multi-character prefix must not start with `0`.
- If `cidr` or `ip` is malformed according to these rules, raise `ValueError`.
- The CIDR IPv4 address does not have to be the canonical network address. Host bits in the CIDR IPv4 address are ignored when checking containment.
  - For example, `192.168.1.99/24` represents the same set of addresses as `192.168.1.0/24`.
- The function returns `True` when the first `prefix` bits of `ip` match the first `prefix` bits of the CIDR IPv4 address; otherwise it returns `False`.
- A prefix of `0` matches every valid IPv4 address.
- A prefix of `32` matches only the exact IPv4 address.
- Inputs must still be fully validated even when the prefix is `0`.
