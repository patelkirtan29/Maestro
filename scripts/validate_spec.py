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

    if not isinstance(data, dict) or not isinstance(data.get("projects"), list):
        print("ERROR: Top-level must be an object with a 'projects' list.")
        sys.exit(1)
    if not data["projects"]:
        print("ERROR: 'projects' is empty — add at least one project.")
        sys.exit(1)

    errors = []
    warnings = []

    for i, proj in enumerate(data["projects"]):
        if not isinstance(proj, dict):
            errors.append(f"projects[{i}]: must be an object")
            continue
        prefix = f"projects[{i}] ({proj.get('name', '?')})"

        if not isinstance(proj.get("name"), str) or not proj["name"].strip():
            errors.append(f"{prefix}: 'name' must be a non-empty string")

        proj_path = proj.get("path")
        if not proj_path or not isinstance(proj_path, str):
            errors.append(f"{prefix}: missing 'path' (must be absolute path to the project directory)")
        elif not Path(proj_path).is_absolute():
            errors.append(f"{prefix}: 'path' must be absolute, got {proj_path!r}")
        elif not Path(proj_path).exists():
            warnings.append(f"{prefix}: path does not exist yet: {proj_path}")

        tasks = proj.get("tasks")
        if not isinstance(tasks, list) or not tasks:
            errors.append(f"{prefix}: 'tasks' must be a non-empty list of strings")
        else:
            for j, t in enumerate(tasks):
                if not isinstance(t, str) or not t.strip():
                    errors.append(f"{prefix}: tasks[{j}] must be a non-empty string")

        if "tier" in proj and proj["tier"] not in ("standard", "fast"):
            errors.append(f"{prefix}: 'tier' must be \"standard\" or \"fast\"")
        if "context" in proj and not isinstance(proj["context"], dict):
            errors.append(f"{prefix}: 'context' must be an object")
        if "description" in proj and not isinstance(proj["description"], str):
            errors.append(f"{prefix}: 'description' must be a string")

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
