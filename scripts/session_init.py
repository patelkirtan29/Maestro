"""
Initialize a new Maestro session directory.
Called by the /maestro-run skill before spawning workers.

Usage:
    python3 scripts/session_init.py <session-id> <projects-json-path>

Outputs the session directory path so the skill can use it.
"""

import json
import re
import secrets
import sys
from datetime import datetime, timezone
from pathlib import Path
from session_state import initialize

ROOT = Path(__file__).resolve().parent.parent
SESSIONS = ROOT / ".maestro" / "sessions"
INDEX = SESSIONS / "index.json"
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,99}$")


def _slug(name: str) -> str:
    """Lowercase, hyphen-separated, [a-z0-9-] only, at most 40 chars."""
    s = re.sub(r"[^a-z0-9]+", "-", str(name).lower()).strip("-")
    return s[:40].strip("-") or "run"


def init_session(session_id: str, spec_path: str) -> str:
    if not ID_RE.match(session_id):
        sys.exit(f"ERROR: invalid session id {session_id!r} (allowed: a-z, 0-9, '-'); "
                 f"generate one with: python3 scripts/session_init.py <spec-path>")
    spec = json.loads(Path(spec_path).read_text())
    session_dir = SESSIONS / session_id
    SESSIONS.mkdir(parents=True, exist_ok=True)
    try:
        session_dir.mkdir()  # exclusive: never reuse or overwrite an existing session
    except FileExistsError:
        sys.exit(f"ERROR: session {session_id} already exists; generate a new id.")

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
    initialize(SESSIONS, manifest)

    (session_dir / "context.md").write_text(
        f"# Session Context — {session_id}\n\n"
        "This file accumulates key decisions and context built up during the session.\n"
        "The leader updates it after each Q&A round.\n\n"
        f"Created: {manifest['created_at']}\n\n"
        "## Projects\n"
        + "\n".join(f"- **{p['name']}** — {p['path']}" for p in manifest["projects"])
        + "\n\n## Decisions & Context\n\n_(none yet)_\n"
    )

    rel = session_dir.relative_to(ROOT) if session_dir.is_relative_to(ROOT) else session_dir
    print(str(rel))
    return str(session_dir)


def make_session_id(spec_path: str) -> str:
    spec = json.loads(Path(spec_path).read_text())
    now = datetime.now()
    slug = _slug(spec["projects"][0]["name"]) if spec.get("projects") else "run"
    return f"{now.strftime('%Y%m%d-%H%M%S')}-{slug}-{secrets.token_hex(2)}"


if __name__ == "__main__":
    if len(sys.argv) == 2:
        # Just generate a session ID
        print(make_session_id(sys.argv[1]))
    elif len(sys.argv) == 3:
        init_session(sys.argv[1], sys.argv[2])
    else:
        print("Usage: session_init.py <session-id> <spec-path>  OR  session_init.py <spec-path>")
        sys.exit(1)
