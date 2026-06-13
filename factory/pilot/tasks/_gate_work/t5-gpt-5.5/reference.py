def canonicalize_path(path: str) -> str:
    if not isinstance(path, str):
        raise TypeError("path must be a string")

    is_absolute = path.startswith("/")
    stack: list[str] = []

    for part in path.split("/"):
        if part == "" or part == ".":
            continue

        if part == "..":
            if is_absolute:
                if stack:
                    stack.pop()
            else:
                if stack and stack[-1] != "..":
                    stack.pop()
                else:
                    stack.append("..")
        else:
            stack.append(part)

    if is_absolute:
        return "/" + "/".join(stack) if stack else "/"

    return "/".join(stack) if stack else "."


__all__ = ["canonicalize_path"]
