def normalize_path(path: str) -> str:
    if not isinstance(path, str):
        raise TypeError("path must be a str")

    is_absolute = path.startswith("/")
    parts = []

    for segment in path.split("/"):
        if segment == "" or segment == ".":
            continue

        if segment == "..":
            if is_absolute:
                if parts:
                    parts.pop()
            else:
                if parts and parts[-1] != "..":
                    parts.pop()
                else:
                    parts.append("..")
        else:
            parts.append(segment)

    if is_absolute:
        return "/" + "/".join(parts) if parts else "/"

    return "/".join(parts) if parts else "."


__all__ = ["normalize_path"]
