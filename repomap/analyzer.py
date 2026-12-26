import ast
from pathlib import Path

SKIP = {"venv", "env", "node_modules", "build", "dist", "__pycache__", "site-packages"}


def module_name(rel):
    parts = list(rel.with_suffix("").parts)
    if parts[0] == "src" and len(parts) > 1:
        parts = parts[1:]
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts) or "__init__"


def imports_of(tree, name, is_package):
    """Yield candidate dotted names for every import in a module."""
    package = name.split(".") if is_package else name.split(".")[:-1]
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield [alias.name]
        elif isinstance(node, ast.ImportFrom):
            base = package[: len(package) - node.level + 1] if node.level else []
            base += node.module.split(".") if node.module else []
            for alias in node.names:
                yield [".".join(base + [alias.name]), ".".join(base)]


def is_entry(path, tree):
    if path.name == "__main__.py":
        return True
    return any(
        isinstance(n, ast.If) and "__name__" in ast.dump(n.test) and "__main__" in ast.dump(n.test)
        for n in tree.body
    )


def analyze(root):
    root = Path(root).resolve()
    modules, parsed, skipped = {}, {}, []
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root)
        if any(p in SKIP or p.startswith(".") for p in rel.parts[:-1]):
            continue
        try:
            source = path.read_bytes()
            tree = ast.parse(source)
        except (SyntaxError, ValueError, OSError, RecursionError):
            skipped.append(rel.as_posix())
            continue
        name = module_name(rel)
        parsed[name] = (tree, path.name == "__init__.py")
        modules[name] = {
            "name": name,
            "path": rel.as_posix(),
            "folder": rel.parent.as_posix(),
            "lines": len(source.splitlines()),
            "doc": (ast.get_docstring(tree) or "").strip().split("\n")[0],
            "entry": is_entry(path, tree),
        }

    for name, (tree, is_package) in parsed.items():
        deps = set()
        parent = name.rpartition(".")[0]
        for candidates in imports_of(tree, name, is_package):
            for target in candidates:
                # The second option covers scripts importing a neighbouring file.
                options = [target, f"{parent}.{target}" if parent else target]
                hit = next((o for o in options if o in modules), None)
                if hit:
                    if hit != name:
                        deps.add(hit)
                    break
        modules[name]["imports"] = sorted(deps)

    order, depth, active = [], {}, set()

    def visit(name):
        if name in depth or name in active:
            return  # already placed, or part of an import cycle
        active.add(name)
        deps = modules[name]["imports"]
        for dep in deps:
            visit(dep)
        active.discard(name)
        depth[name] = 1 + max((depth[d] for d in deps if d in depth), default=-1)
        order.append(name)

    for name in sorted(modules):
        visit(name)
    for name, m in modules.items():
        m["depth"] = depth[name]
        m["used_by"] = sorted(n for n, other in modules.items() if name in other["imports"])

    return {"repo": root.name, "modules": [modules[n] for n in order], "skipped": skipped}