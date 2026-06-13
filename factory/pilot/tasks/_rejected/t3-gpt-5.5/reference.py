__all__ = ["compare_versions"]

_ALLOWED_IDENTIFIER_CHARS = set(
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "0123456789"
    "-"
)


def compare_versions(left: str, right: str) -> int:
    if not isinstance(left, str) or not isinstance(right, str):
        raise TypeError("both arguments must be strings")

    left_parsed = _parse_version(left)
    right_parsed = _parse_version(right)

    core_cmp = _compare_core(left_parsed["core"], right_parsed["core"])
    if core_cmp != 0:
        return core_cmp

    return _compare_prerelease(left_parsed["prerelease"], right_parsed["prerelease"])


def _parse_version(version: str) -> dict:
    if version == "":
        raise ValueError("version string must not be empty")

    if version.count("+") > 1:
        raise ValueError("version string must contain at most one '+' separator")

    if "+" in version:
        before_build, build = version.split("+", 1)
        if build == "":
            raise ValueError("build metadata must not be empty")
        _validate_identifier_list(build, "build metadata")
    else:
        before_build = version

    if "-" in before_build:
        core_text, prerelease_text = before_build.split("-", 1)
        if prerelease_text == "":
            raise ValueError("prerelease must not be empty")
        prerelease = _parse_prerelease(prerelease_text)
    else:
        core_text = before_build
        prerelease = None

    core = _parse_core(core_text)
    return {"core": core, "prerelease": prerelease}


def _parse_core(core_text: str) -> list[int]:
    if core_text == "":
        raise ValueError("core must not be empty")

    parts = core_text.split(".")
    if any(part == "" for part in parts):
        raise ValueError("core identifiers must not be empty")

    core = []
    for part in parts:
        if not part.isdigit():
            raise ValueError("core identifiers must contain only digits")
        core.append(int(part))
    return core


def _parse_prerelease(prerelease_text: str) -> list[tuple[bool, int | str]]:
    _validate_identifier_list(prerelease_text, "prerelease")
    parsed = []
    for identifier in prerelease_text.split("."):
        if identifier.isdigit():
            parsed.append((True, int(identifier)))
        else:
            parsed.append((False, identifier))
    return parsed


def _validate_identifier_list(text: str, name: str) -> None:
    parts = text.split(".")
    if any(part == "" for part in parts):
        raise ValueError(f"{name} identifiers must not be empty")

    for part in parts:
        if any(char not in _ALLOWED_IDENTIFIER_CHARS for char in part):
            raise ValueError(f"{name} identifiers contain an invalid character")


def _compare_core(left: list[int], right: list[int]) -> int:
    max_length = max(len(left), len(right))
    for index in range(max_length):
        left_value = left[index] if index < len(left) else 0
        right_value = right[index] if index < len(right) else 0
        if left_value < right_value:
            return -1
        if left_value > right_value:
            return 1
    return 0


def _compare_prerelease(
    left: list[tuple[bool, int | str]] | None,
    right: list[tuple[bool, int | str]] | None,
) -> int:
    if left is None and right is None:
        return 0
    if left is None:
        return 1
    if right is None:
        return -1

    shared_length = min(len(left), len(right))
    for index in range(shared_length):
        left_is_numeric, left_value = left[index]
        right_is_numeric, right_value = right[index]

        if left_is_numeric and right_is_numeric:
            if left_value < right_value:
                return -1
            if left_value > right_value:
                return 1
        elif left_is_numeric and not right_is_numeric:
            return -1
        elif not left_is_numeric and right_is_numeric:
            return 1
        else:
            if left_value < right_value:
                return -1
            if left_value > right_value:
                return 1

    if len(left) < len(right):
        return -1
    if len(left) > len(right):
        return 1
    return 0
