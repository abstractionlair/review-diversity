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
            else:
                if not is_absolute:
                    parts.append("..")
            continue

        parts.append(component)

    if is_absolute:
        return "/" + "/".join(parts) if parts else "/"

    return "/".join(parts) if parts else "."


__all__ = ["normalize_path"]
