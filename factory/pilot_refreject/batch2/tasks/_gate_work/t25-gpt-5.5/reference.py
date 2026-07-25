def normalize_unix_path(path: str) -> str:
    if not isinstance(path, str):
        raise TypeError("path must be a string")

    is_absolute = path.startswith("/")
    parts = []

    for component in path.split("/"):
        if component == "" or component == ".":
            continue

        if component == "..":
            if is_absolute:
                if parts:
                    parts.pop()
            else:
                if parts and parts[-1] != "..":
                    parts.pop()
                else:
                    parts.append("..")
        else:
            parts.append(component)

    if is_absolute:
        if not parts:
            return "/"
        return "/" + "/".join(parts)

    if not parts:
        return "."
    return "/".join(parts)


__all__ = ["normalize_unix_path"]
