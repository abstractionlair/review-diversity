def normalize_unix_path(path: str) -> str:
    if not isinstance(path, str):
        raise TypeError("path must be a string")

    is_absolute = path.startswith("/")
    components = []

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
