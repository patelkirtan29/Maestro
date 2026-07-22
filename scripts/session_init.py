"""
Initialize a new Maestro session directory.
Called by the /maestro-run skill before spawning workers.

Usage:
    python3 scripts/session_init.py <session-id> <projects-json-path>

Outputs the session directory path so the skill can use it.
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def init_session(session_id: str, spec_path: str) -> str:
    spec = json.loads(Path(spec_path).read_text())
    session_dir = Path(f".maestro/sessions/{session_id}")
    session_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "id": session_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "active",
        "projects": [
            {
                "name": p["name"],
                "path": p.get("path", ""),
                "task_count": len(p.get("tasks", [])),
            }
            for p in spec["projects"]
        ],
    }
    (session_dir / "manifest.json").write_text(json.dumps(manifest, indent=2))

    tasks_data = {"session_id": session_id, "tasks": []}
    (session_dir / "tasks.json").write_text(json.dumps(tasks_data, indent=2))

    qa_data = {"session_id": session_id, "questions": []}
    (session_dir / "qa.json").write_text(json.dumps(qa_data, indent=2))

    (session_dir / "context.md").write_text(
        f"# Session Context — {session_id}\n\n"
        "This file accumulates key decisions and context built up during the session.\n"
        "The leader updates it after each Q&A round.\n\n"
        f"Created: {manifest['created_at']}\n\n"
        "## Projects\n"
        + "\n".join(f"- **{p['name']}** — {p['path']}" for p in manifest["projects"])
        + "\n\n## Decisions & Context\n\n_(none yet)_\n"
    )

    # Register in index
    index_path = Path(".maestro/sessions/index.json")
    index = json.loads(index_path.read_text())
    index["sessions"].insert(0, {
        "id": session_id,
        "created_at": manifest["created_at"],
        "status": "active",
        "projects": [p["name"] for p in manifest["projects"]],
    })
    index_path.write_text(json.dumps(index, indent=2))

    print(str(session_dir))
    return str(session_dir)


def make_session_id(spec_path: str) -> str:
    spec = json.loads(Path(spec_path).read_text())
    now = datetime.now()
    slug = spec["projects"][0]["name"].lower().replace(" ", "-") if spec.get("projects") else "run"
    return f"{now.strftime('%Y%m%d-%H%M%S')}-{slug}"


if __name__ == "__main__":
    if len(sys.argv) == 2:
        # Just generate a session ID
        print(make_session_id(sys.argv[1]))
    elif len(sys.argv) == 3:
        init_session(sys.argv[1], sys.argv[2])
    else:
        print("Usage: session_init.py <session-id> <spec-path>  OR  session_init.py <spec-path>")
        sys.exit(1)
