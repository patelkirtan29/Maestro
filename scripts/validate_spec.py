"""
Validate a projects.json spec before running /maestro-run.

Usage:
    python3 scripts/validate_spec.py examples/projects.json
"""

import json
import sys
from pathlib import Path


def validate(path: str) -> None:
    p = Path(path)
    if not p.exists():
        print(f"ERROR: File not found: {path}")
        sys.exit(1)

    try:
        data = json.loads(p.read_text())
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON — {e}")
        sys.exit(1)

    if "projects" not in data or not isinstance(data["projects"], list):
        print("ERROR: Top-level key 'projects' must be a list.")
        sys.exit(1)

    errors = []
    warnings = []

    for i, proj in enumerate(data["projects"]):
        prefix = f"projects[{i}] ({proj.get('name', '?')})"

        if not proj.get("name"):
            errors.append(f"{prefix}: missing 'name'")

        proj_path = proj.get("path")
        if not proj_path:
            errors.append(f"{prefix}: missing 'path' (must be absolute path to the project directory)")
        elif not Path(proj_path).exists():
            warnings.append(f"{prefix}: path does not exist yet: {proj_path}")

        if not proj.get("tasks") or not isinstance(proj["tasks"], list) or len(proj["tasks"]) == 0:
            errors.append(f"{prefix}: 'tasks' must be a non-empty list of strings")

    if errors:
        print("Validation FAILED:")
        for e in errors:
            print(f"  ✗ {e}")
        sys.exit(1)

    if warnings:
        print("Warnings:")
        for w in warnings:
            print(f"  ⚠ {w}")
        print()

    # Print preview
    print(f"✓ Valid spec — {len(data['projects'])} project(s)\n")
    for proj in data["projects"]:
        path_exists = "✓" if Path(proj["path"]).exists() else "✗ (not found)"
        print(f"  {path_exists}  {proj['name']}")
        print(f"       path: {proj['path']}")
        if proj.get("context"):
            print(f"       context: {proj['context']}")
        for task in proj["tasks"]:
            print(f"       • {task}")
        print()

    print("Ready. In Claude Code, run:")
    print(f"  /maestro-run {path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/validate_spec.py <path-to-projects.json>")
        sys.exit(1)
    validate(sys.argv[1])
