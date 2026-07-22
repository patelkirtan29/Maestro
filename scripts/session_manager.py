"""
Maestro session manager — browse, inspect, and export sessions.

Commands:
    python3 scripts/session_manager.py list
    python3 scripts/session_manager.py show <session-id>
    python3 scripts/session_manager.py context <session-id>
    python3 scripts/session_manager.py tasks <session-id>
    python3 scripts/session_manager.py qa <session-id>
    python3 scripts/session_manager.py export <session-id>
"""

import json
import sys
from datetime import datetime
from pathlib import Path

SESSIONS_DIR = Path(".maestro/sessions")


def _load(session_id: str, filename: str) -> dict:
    path = SESSIONS_DIR / session_id / filename
    return json.loads(path.read_text()) if path.exists() else {}


def cmd_list() -> None:
    index_path = SESSIONS_DIR / "index.json"
    if not index_path.exists():
        print("No sessions found. Run /maestro-run first.")
        return
    index = json.loads(index_path.read_text())
    sessions = index.get("sessions", [])
    if not sessions:
        print("No sessions yet.")
        return

    print(f"{'ID':<30} {'Status':<10} {'Projects'}")
    print("-" * 70)
    for s in sessions:
        projects = ", ".join(s.get("projects", []))
        print(f"{s['id']:<30} {s.get('status','?'):<10} {projects}")


def cmd_show(session_id: str) -> None:
    manifest = _load(session_id, "manifest.json")
    if not manifest:
        print(f"Session not found: {session_id}")
        return

    print(f"\n{'='*60}")
    print(f"Session: {session_id}")
    print(f"Created: {manifest.get('created_at', '?')}")
    print(f"Status:  {manifest.get('status', '?')}")
    print(f"\nProjects:")
    for p in manifest.get("projects", []):
        print(f"  • {p['name']} ({p.get('task_count', '?')} tasks) → {p.get('path', '')}")

    tasks_data = _load(session_id, "tasks.json")
    tasks = tasks_data.get("tasks", [])
    if tasks:
        from collections import Counter
        counts = Counter(t.get("status", "?") for t in tasks)
        print(f"\nTasks: {len(tasks)} total")
        for status, n in counts.items():
            print(f"  {status}: {n}")

    qa_data = _load(session_id, "qa.json")
    questions = qa_data.get("questions", [])
    pending = sum(1 for q in questions if q.get("status") == "pending")
    answered = sum(1 for q in questions if q.get("status") == "answered")
    if questions:
        print(f"\nQ&A: {len(questions)} question(s) — {answered} answered, {pending} pending")


def cmd_context(session_id: str) -> None:
    path = SESSIONS_DIR / session_id / "context.md"
    if not path.exists():
        print(f"No context file for session: {session_id}")
        return
    print(path.read_text())


def cmd_tasks(session_id: str) -> None:
    tasks_data = _load(session_id, "tasks.json")
    tasks = tasks_data.get("tasks", [])
    if not tasks:
        print("No tasks recorded for this session.")
        return

    for t in tasks:
        status_icon = {"completed": "✓", "failed": "✗", "in_progress": "→", "pending": "○",
                       "blocked_on_question": "?"}.get(t.get("status", ""), "•")
        print(f"\n{status_icon} [{t.get('id', '?')}] {t.get('description', '')}")
        print(f"  Project: {t.get('project', '?')} | Role: {t.get('role', '?')} | Status: {t.get('status', '?')}")
        if t.get("result"):
            print(f"  Result: {t['result'][:120]}{'...' if len(t['result']) > 120 else ''}")
        if t.get("questions"):
            print(f"  Questions: {len(t['questions'])}")


def cmd_qa(session_id: str) -> None:
    qa_data = _load(session_id, "qa.json")
    questions = qa_data.get("questions", [])
    if not questions:
        print("No Q&A recorded for this session.")
        return

    for q in questions:
        status_icon = "✓" if q.get("status") == "answered" else "?"
        print(f"\n{status_icon} [{q.get('id', '?')}] Task: {q.get('task_id', '?')}")
        print(f"  Q: {q.get('question', '')}")
        if q.get("answer"):
            print(f"  A: {q['answer']}")
        else:
            print(f"  A: (pending)")


def cmd_export(session_id: str) -> None:
    """Export a full session summary to a markdown file."""
    session_dir = SESSIONS_DIR / session_id
    if not session_dir.exists():
        print(f"Session not found: {session_id}")
        return

    manifest = _load(session_id, "manifest.json")
    tasks_data = _load(session_id, "tasks.json")
    qa_data = _load(session_id, "qa.json")
    context_path = session_dir / "context.md"
    summary_path = session_dir / "summary.md"

    lines = [
        f"# Maestro Session Export: {session_id}",
        f"\nCreated: {manifest.get('created_at', '?')}  |  Status: {manifest.get('status', '?')}",
        "\n## Projects\n",
    ]
    for p in manifest.get("projects", []):
        lines.append(f"- **{p['name']}** — `{p.get('path', '')}`")

    tasks = tasks_data.get("tasks", [])
    lines.append(f"\n## Tasks ({len(tasks)} total)\n")
    for t in tasks:
        lines.append(f"### {t.get('id', '?')} — {t.get('description', '')}")
        lines.append(f"- **Project:** {t.get('project', '?')}")
        lines.append(f"- **Status:** {t.get('status', '?')}")
        if t.get("result"):
            lines.append(f"- **Result:** {t['result']}")
        lines.append("")

    questions = qa_data.get("questions", [])
    if questions:
        lines.append(f"\n## Q&A Log ({len(questions)} question(s))\n")
        for q in questions:
            lines.append(f"**Q [{q.get('task_id', '?')}]:** {q.get('question', '')}")
            lines.append(f"**A:** {q.get('answer', '(unanswered)')}\n")

    if context_path.exists():
        lines.append("\n## Session Context\n")
        lines.append(context_path.read_text())

    if summary_path.exists():
        lines.append("\n## Final Summary\n")
        lines.append(summary_path.read_text())

    output = Path(f"maestro_session_{session_id}.md")
    output.write_text("\n".join(lines))
    print(f"Exported to: {output}")


COMMANDS = {
    "list": lambda args: cmd_list(),
    "show": lambda args: cmd_show(args[0]) if args else print("Usage: show <session-id>"),
    "context": lambda args: cmd_context(args[0]) if args else print("Usage: context <session-id>"),
    "tasks": lambda args: cmd_tasks(args[0]) if args else print("Usage: tasks <session-id>"),
    "qa": lambda args: cmd_qa(args[0]) if args else print("Usage: qa <session-id>"),
    "export": lambda args: cmd_export(args[0]) if args else print("Usage: export <session-id>"),
}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        sys.exit(1)
    COMMANDS[sys.argv[1]](sys.argv[2:])
