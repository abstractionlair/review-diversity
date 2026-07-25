__all__ = ["normalize_int_ranges"]


def normalize_int_ranges(spec: str) -> list[tuple[int, int]]:
    if not isinstance(spec, str):
        raise TypeError("spec must be a string")

    if spec.strip() == "":
        return []

    ranges: list[tuple[int, int]] = []

    for raw_item in spec.split(","):
        item = raw_item.strip()
        if item == "":
            raise ValueError("empty range item")

        if ".." in item:
            parts = item.split("..")
            if len(parts) != 2:
                raise ValueError(f"invalid range item: {raw_item!r}")

            start_text = parts[0].strip()
            end_text = parts[1].strip()

            if not _is_valid_integer(start_text) or not _is_valid_integer(end_text):
                raise ValueError(f"invalid range item: {raw_item!r}")

            start = int(start_text)
            end = int(end_text)

            if start > end:
                raise ValueError("range start cannot be greater than range end")

            ranges.append((start, end))
        else:
            if not _is_valid_integer(item):
                raise ValueError(f"invalid integer item: {raw_item!r}")

            value = int(item)
            ranges.append((value, value))

    if not ranges:
        return []

    ranges.sort(key=lambda pair: pair[0])

    normalized: list[tuple[int, int]] = []
    for start, end in ranges:
        if not normalized:
            normalized.append((start, end))
            continue

        last_start, last_end = normalized[-1]
        if start <= last_end + 1:
            normalized[-1] = (last_start, max(last_end, end))
        else:
            normalized.append((start, end))

    return normalized


def _is_valid_integer(text: str) -> bool:
    if text == "":
        return False

    if text[0] == "-":
        digits = text[1:]
    else:
        digits = text

    return digits != "" and digits.isdecimal()
