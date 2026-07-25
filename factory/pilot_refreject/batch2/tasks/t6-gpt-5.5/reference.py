__all__ = ["normalize_posix_path"]


def normalize_posix_path(path: str) -> str:
    if not isinstance(path, str):
        raise TypeError("path must be a str")

    is_absolute = path.startswith("/")
    components: list[str] = []

    for component in path.split("/"):
        if component == "" or component == ".":
            continue

        if component == "..":
            if is_absolute:
                if components:
                    components.pop()
            else:
                if components and components[-1] != "..":
                    components.pop()
                else:
                    components.append(component)
        else:
            components.append(component)

    if is_absolute:
        if not components:
            return "/"
        return "/" + "/".join(components)

    if not components:
        return "."
    return "/".join(components)
