def normalize_posix_path(path: str) -> str:
    if not isinstance(path, str):
        raise TypeError("path must be a str")

    is_absolute = path.startswith("/")
    components = []

    for component in path.split("/"):
        if component == "" or component == ".":
            continue

        if component == "..":
            if components and components[-1] != "..":
                components.pop()
            elif not is_absolute:
                components.append("..")
        else:
            components.append(component)

    if is_absolute:
        if not components:
            return "/"
        return "/" + "/".join(components)

    if not components:
        return "."
    return "/".join(components)
