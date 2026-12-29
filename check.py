"""Check explicit Rojo mappings without reading game source files."""
import argparse
import json
from pathlib import Path, PureWindowsPath
import sys


def inspect_path(base, root, value):
    optional = isinstance(value, dict) and set(value) == {"optional"}
    if optional:
        value = value["optional"]
    if not isinstance(value, str) or not value.strip() or "\0" in value:
        return "invalid"
    if PureWindowsPath(value).anchor:
        return "absolute"
    target = base / value.replace("\\", "/")
    if not target.resolve().is_relative_to(root):
        return "outside"
    if not target.exists():
        return "optional-missing" if optional else "missing"
    return "ok"


def audit(project, root=None):
    project = project.resolve(strict=True)
    root = root.resolve(strict=True) if root else project.parent
    if not root.is_dir() or not project.is_relative_to(root):
        raise ValueError("Choose a root directory containing the project file")
    data = json.loads(project.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not isinstance(data.get("tree"), dict):
        raise ValueError("Expected a project with a tree object")
    rows = []

    def walk(node, name):
        if not isinstance(node, dict):
            raise ValueError(f"Expected an object at {name}")
        if "$path" in node:
            value = node["$path"]
            status = inspect_path(project.parent, root, value)
            rows.append(dict(node=name, path=value, status=status))
        for key, child in node.items():
            if not key.startswith("$"):
                walk(child, f"{name}/{key}")

    walk(data["tree"], "tree")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, nargs="?", default=Path("default.project.json"))
    parser.add_argument("--root", type=Path, help="Repository boundary (default: project directory)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        rows = audit(args.project, args.root)
    except (OSError, ValueError, RuntimeError) as error:
        print(f"Cannot check project: {error}", file=sys.stderr)
        return 2
    failures = sum(row["status"] not in ("ok", "optional-missing") for row in rows)
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        for row in rows:
            print(row["status"], json.dumps(row["node"]), json.dumps(row["path"]))
        print(f"{len(rows)} mappings checked, {failures} issues")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
