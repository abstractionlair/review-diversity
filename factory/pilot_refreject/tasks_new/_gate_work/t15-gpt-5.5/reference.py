__all__ = ["normalize_path"]


def normalize_path(path: str) -> str:
    if not isinstance(path, str):
        raise TypeError("path must be a string")

    if path == "":
        return "."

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
                parts.append("..")
        else:
            parts.append(component)

    if is_absolute:
        return "/" + "/".join(parts) if parts else "/"

    return "/".join(parts) if parts else "."
