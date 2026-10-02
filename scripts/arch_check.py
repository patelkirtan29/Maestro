"""
Stop hook: keep ARCHITECTURE.md current.

When any architecture-relevant file is newer than ARCHITECTURE.md, block the
stop once and ask Claude to update the doc (sections + change-log line).
`stop_hook_active` in the hook input means Claude is already continuing from
this hook, so it never blocks twice in a row.

    python3 scripts/arch_check.py            # hook mode (reads hook JSON on stdin)
    python3 scripts/arch_check.py --list     # print stale files, exit 1 if any
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "ARCHITECTURE.md"
WATCHED = [
    "scripts/*.py",
    "orchestrator/**/*.md",
    ".agents/skills/**/*.md",
    ".claude/commands/*.md",
    ".claude/settings.local.json",
    ".maestro/config.json",
    ".maestro/bridge/agents.json",
    "CLAUDE.md",
    "AGENTS.md",
    "mcp-servers/*/src/**/*",
]


def stale_files() -> list:
    doc_mtime = DOC.stat().st_mtime if DOC.exists() else 0
    seen = set()
    for pattern in WATCHED:
        for p in ROOT.glob(pattern):
            if p.is_file() and p.stat().st_mtime > doc_mtime:
                seen.add(str(p.relative_to(ROOT)))
    return sorted(seen)


def main() -> None:
    if "--list" in sys.argv:
        files = stale_files()
        print("\n".join(files) or "ARCHITECTURE.md is current")
        sys.exit(1 if files else 0)
    try:
        hook = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        hook = {}
    if hook.get("stop_hook_active"):
        return
    files = stale_files()
    if not files:
        return
    shown = ", ".join(files[:8]) + (f" (+{len(files) - 8} more)" if len(files) > 8 else "")
    print(json.dumps({
        "decision": "block",
        "reason": (f"Architecture-relevant files changed after ARCHITECTURE.md: {shown}. "
                   "Update the affected ARCHITECTURE.md sections and add a dated change-log line "
                   "(a one-line entry is enough for a non-architectural edit), then finish."),
    }))


if __name__ == "__main__":
    main()
