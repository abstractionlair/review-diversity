def canonicalize_path(path: str, cwd: str = "/") -> str:
    if not isinstance(path, str) or not isinstance(cwd, str):
        raise TypeError("path and cwd must both be strings")

    if not cwd.startswith("/"):
        raise ValueError("cwd must be an absolute path")

    def apply_components(components, stack):
        for component in components:
            if component == "" or component == ".":
                continue
            if component == "..":
                if stack:
                    stack.pop()
            else:
                stack.append(component)
        return stack

    cwd_stack = apply_components(cwd.split("/"), [])

    if path.startswith("/"):
        stack = []
    else:
        stack = list(cwd_stack)

    apply_components(path.split("/"), stack)

    if not stack:
        return "/"
    return "/" + "/".join(stack)
