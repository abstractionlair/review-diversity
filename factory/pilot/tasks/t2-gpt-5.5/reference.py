def normalize_path(path: str) -> str:
    if not isinstance(path, str):
        raise TypeError("path must be a string")

    is_absolute = path.startswith("/")
    parts = []

    for component in path.split("/"):
        if component == "" or component == ".":
            continue

        if component == "..":
            if parts and parts[-1] != "..":
                parts.pop()
            elif is_absolute:
                continue
            else:
                parts.append(component)
        else:
            parts.append(component)

    if is_absolute:
        if not parts:
            return "/"
        return "/" + "/".join(parts)

    if not parts:
        return "."
    return "/".join(parts)


__all__ = ["normalize_path"]
