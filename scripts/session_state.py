"""Serialized session mutations. Run with --help for the CLI contract.

All writers share sessions/.state.lock. Each JSON publication is atomic; multiple
files are not a transaction. Finalization can be repeated after interruption to
repair the manifest/index projection. Project ownership is a persistent lease,
not an OS lock held by a short-lived CLI process.
"""
import argparse
from datetime import datetime, timezone
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import time
import uuid

DEFAULT_ROOT = Path(__file__).resolve().parent.parent / '.maestro' / 'sessions'
TERMINAL = {'completed', 'incomplete', 'failed', 'cancelled'}
TTL = 7200


def atomic_write(path, value):
    path = Path(path)
    fd, name = tempfile.mkstemp(prefix='.' + path.name + '.', dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as stream:
            json.dump(value, stream, indent=2)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


@contextmanager
def locked(root):
    root.mkdir(parents=True, exist_ok=True)
    with (root / '.state.lock').open('a') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        yield


def read(path):
    return json.loads(path.read_text())


def session_dir(root, sid):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,99}', sid):
        raise ValueError('invalid session id')
    path = root / sid
    if path.resolve().parent != root.resolve():
        raise ValueError('session must be contained in sessions directory')
    return path


def write_index(root, manifest):
    path = root / 'index.json'
    index = read(path) if path.exists() else {'sessions': []}
    entry = {k: manifest[k] for k in ('id', 'created_at', 'status')}
    entry['projects'] = [p['name'] for p in manifest['projects']]
    index['sessions'] = [entry] + [s for s in index['sessions'] if s['id'] != manifest['id']]
    atomic_write(path, index)


def initialize(root, manifest):
    """Publish an exclusively created session and register it under the shared lock."""
    root = Path(root)
    directory = session_dir(root, manifest['id'])
    with locked(root):
        atomic_write(directory / 'tasks.json', {'session_id': manifest['id'], 'tasks': []})
        atomic_write(directory / 'qa.json', {'session_id': manifest['id'], 'questions': []})
        atomic_write(directory / 'manifest.json', manifest)
        write_index(root, manifest)


def project_file(root, path):
    canonical = str(Path(path).expanduser().resolve())
    directory = root / '.project-locks'
    directory.mkdir(exist_ok=True)
    return directory / (hashlib.sha256(canonical.encode()).hexdigest() + '.json'), canonical


def acquire(root, sid, path, now, ttl, takeover):
    lock, canonical = project_file(root, path)
    if lock.exists():
        holder = read(lock)
        if holder['session_id'] == sid:
            return holder
        manifest = session_dir(root, holder['session_id']) / 'manifest.json'
        ended = manifest.exists() and read(manifest)['status'] in TERMINAL
        stale = ended or now - holder['acquired_at'] > ttl
        if not (takeover and stale):
            raise ValueError(f"project {canonical} held by session {holder['session_id']}"
                             + (' (stale; explicit --takeover required)' if stale else ''))
    holder = {'session_id': sid, 'path': canonical, 'acquired_at': now}
    atomic_write(lock, holder)
    return holder


def eligible(task, now, ttl, reclaim):
    return task['status'] == 'pending' or (
        reclaim and task['status'] == 'in_progress' and
        now - task.get('claimed_at', now) > ttl)


def find_cycle(graph):
    """Return a dependency cycle as a list of ids (first == last), or None."""
    state, stack = {}, []

    def visit(node):
        state[node] = 1
        stack.append(node)
        for dep in graph.get(node, []):
            if state.get(dep) == 1:
                return stack[stack.index(dep):] + [dep]
            if dep not in state:
                found = visit(dep)
                if found:
                    return found
        stack.pop()
        state[node] = 2
        return None

    for node in graph:
        if node not in state:
            found = visit(node)
            if found:
                return found
    return None


def dependency_state(tasks):
    """Map task id -> ('ready',) | ('blocked', ids) | ('waiting', ids) from depends_on.

    blocked: a prerequisite failed/cancelled (directly or through its own prerequisites).
    waiting: no prerequisite is dead, but some are not yet completed.
    """
    by_id = {t['id']: t for t in tasks}
    memo = {}

    def resolve(tid):
        if tid in memo:
            return memo[tid]
        memo[tid] = ('ready', [])  # cycle guard; add-tasks rejects cycles
        dead, pending = [], []
        for dep in by_id[tid].get('depends_on', []):
            status = by_id[dep]['status']
            if status == 'completed':
                continue
            if status in ('failed', 'cancelled') or resolve(dep)[0] == 'blocked':
                dead.append(dep)
            else:
                pending.append(dep)
        memo[tid] = ('blocked', dead) if dead else ('waiting', pending) if pending else ('ready', [])
        return memo[tid]

    return {tid: resolve(tid) for tid in by_id}


def change(root, sid, action, *, now=None, ttl=TTL, **args):
    root = Path(root)
    directory = session_dir(root, sid)
    now = time.time() if now is None else now
    if ttl <= 0:
        raise ValueError('TTL must be positive')
    with locked(root):
        manifest = read(directory / 'manifest.json')
        tasks_doc = read(directory / 'tasks.json')
        qa = read(directory / 'qa.json')
        tasks = tasks_doc['tasks']
        if action == 'archive':
            if manifest['status'] != 'completed':
                raise ValueError('only completed sessions can be archived')
            archive = root / '.archive'
            archive.mkdir(exist_ok=True)
            destination = archive / (sid + '-' + uuid.uuid4().hex)
            # Remove the index entry first; a crash leaves a recoverable directory.
            index = read(root / 'index.json')
            index['sessions'] = [s for s in index['sessions'] if s['id'] != sid]
            atomic_write(root / 'index.json', index)
            os.rename(directory, destination)
            return {'archived': str(destination)}
        if action == 'add-tasks':
            additions = args['tasks']
            ids = {t['id'] for t in tasks}
            for task in additions:
                if (not isinstance(task, dict) or not all(isinstance(task.get(k), str) and task[k]
                        for k in ('id', 'project', 'project_path', 'role', 'description'))):
                    raise ValueError('tasks require nonempty id, project, project_path, role, description')
                if task['id'] in ids:
                    raise ValueError('duplicate task id: ' + task['id'])
                ids.add(task['id'])
                deps = task.get('depends_on', [])
                if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
                    raise ValueError(f"depends_on of {task['id']} must be a list of task ids")
                if task['id'] in deps:
                    raise ValueError('task depends on itself: ' + task['id'])
            for task in additions:
                unknown = [d for d in task.get('depends_on', []) if d not in ids]
                if unknown:
                    raise ValueError(f"task {task['id']} depends on unknown task: " + ', '.join(unknown))
            graph = {t['id']: t.get('depends_on', []) for t in tasks + additions}
            cycle = find_cycle(graph)
            if cycle:
                raise ValueError('dependency cycle: ' + ' -> '.join(cycle))
            for task in additions:
                tasks.append({**task, 'status': 'pending'})
            atomic_write(directory / 'tasks.json', tasks_doc)
            return {'added': len(additions)}
        if action == 'dispatch':
            groups = {}
            undispatched, blocked, waiting = [], [], []
            deps = dependency_state(tasks)
            for task in tasks:
                kind, ids = deps[task['id']]
                if task['status'] == 'completed':
                    continue
                if task['status'] == 'pending' and kind != 'ready':
                    (blocked if kind == 'blocked' else waiting).append(
                        {'id': task['id'], 'reason': ('blocked by ' if kind == 'blocked'
                         else 'waiting on ') + ', '.join(ids), 'depends_on': ids})
                elif eligible(task, now, ttl, args.get('reclaim_stale', False)):
                    key = (task['project'], task['project_path'], task['role'])
                    groups.setdefault(key, []).append(task)
                else:
                    undispatched.append({'id': task['id'], 'reason': task['status']})
            result = {'groups': [{'project': k[0], 'project_path': k[1], 'role': k[2], 'tasks': v}
                                 for k, v in groups.items()],
                      'undispatched': undispatched, 'blocked': blocked, 'waiting': waiting}
            if groups and (waiting or blocked):
                result['next'] = ('Run these groups, then dispatch again: '
                                  f'{len(waiting)} waiting task(s) become ready as prerequisites complete.')
            elif waiting:
                result['next'] = ('Nothing ready; waiting tasks depend on in-progress or '
                                  'unanswered work. Dispatch again after those finish.')
            elif blocked and not groups:
                result['next'] = ('Nothing ready; blocked tasks need their failed/cancelled '
                                  'prerequisites retried (retry <task>) first.')
            return result
        if action == 'lock-project':
            holder = acquire(root, sid, args['path'], now, ttl, args.get('takeover', False))
            manifest['status'] = 'active'
            manifest.pop('ended_at', None)
            atomic_write(directory / 'manifest.json', manifest)
            write_index(root, manifest)
            return holder
        if action == 'set-session-status':
            requested = args['status']
            if requested == 'active':
                status = 'active'
            else:
                if any(t['status'] == 'in_progress' for t in tasks):
                    raise ValueError('workers still claimed; stop them and fail/block their tasks before ending')
                statuses = {t['status'] for t in tasks}
                status = ('cancelled' if requested == 'cancelled' else
                          'completed' if tasks and statuses == {'completed'} else
                          'failed' if 'failed' in statuses else 'incomplete')
            manifest['status'] = status
            if status == 'active':
                manifest.pop('ended_at', None)
            else:
                manifest['ended_at'] = now
            atomic_write(directory / 'manifest.json', manifest)
            write_index(root, manifest)
            if status in TERMINAL:
                for lock in (root / '.project-locks').glob('*.json'):
                    if read(lock)['session_id'] == sid:
                        lock.unlink()
            return {'status': status}
        if action == 'answer':
            question = next((q for q in qa['questions'] if q['id'] == args['question']), None)
            if question is None:
                raise ValueError('unknown question')
            question.update(status='answered', answer=args['text'], answered_at=now)
            atomic_write(directory / 'qa.json', qa)
            task = next(t for t in tasks if t['id'] == question['task_id'])
            if task['status'] == 'blocked_on_question' and all(
                    q['status'] == 'answered' for q in qa['questions'] if q['task_id'] == task['id']):
                task['status'] = 'pending'
                atomic_write(directory / 'tasks.json', tasks_doc)
            return question
        task = next((t for t in tasks if t['id'] == args.get('task')), None)
        if task is None:
            raise ValueError('unknown task')
        if action == 'retry':
            if task['status'] not in {'failed', 'blocked', 'cancelled'}:
                raise ValueError('retry requires a failed, blocked or cancelled task')
            task['status'] = 'pending'
        elif action == 'claim':
            if not eligible(task, now, ttl, args.get('reclaim_stale', False)):
                raise ValueError('task is not pending or explicitly reclaimable')
            kind, ids = dependency_state(tasks)[task['id']]
            if kind != 'ready':
                raise ValueError(f"task {task['id']} is {kind} on: " + ', '.join(ids))
            acquire(root, sid, task['project_path'], now, ttl, args.get('takeover', False))
            task.update(status='in_progress', owner=args['owner'], claimed_at=now,
                        claim_token=uuid.uuid4().hex)
            manifest['status'] = 'active'
            manifest.pop('ended_at', None)
            atomic_write(directory / 'manifest.json', manifest)
            write_index(root, manifest)
        else:
            if task.get('claim_token') != args.get('token') or not args.get('token'):
                raise ValueError('claim token mismatch')
            if task['status'] != 'in_progress':
                raise ValueError('task is not in progress')
            lock, _ = project_file(root, task['project_path'])
            if not lock.exists() or read(lock)['session_id'] != sid:
                raise ValueError('project ownership lost')
            if action == 'ask':
                question = {'id': 'q_' + uuid.uuid4().hex, 'task_id': task['id'],
                            'agent': task['owner'], 'question': args['text'],
                            'context': args.get('context', ''), 'status': 'pending', 'answer': None}
                qa['questions'].append(question)
                atomic_write(directory / 'qa.json', qa)
                task['status'] = 'blocked_on_question'
            elif action in {'complete', 'fail', 'block'}:
                task.update(status={'complete': 'completed', 'fail': 'failed', 'block': 'blocked'}[action],
                            result=args.get('text', ''), files_changed=args.get('files', []))
            else:
                raise ValueError('unknown action')
        atomic_write(directory / 'tasks.json', tasks_doc)
        if action == 'claim':
            record = {'event': 'describe', 'agent_id': args['owner'], 'session_id': sid,
                      'session': sid, 'task': task['id'], 'role': task['role'],
                      'description': f"Maestro session {sid}: {task['description']}",
                      'ts': datetime.fromtimestamp(now, timezone.utc).isoformat()}
            with (root.parent / 'agent_log.jsonl').open('a') as stream:
                stream.write(json.dumps(record) + '\n')
        return question if action == 'ask' else task


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--sessions-dir', type=Path, default=DEFAULT_ROOT)
    sub = parser.add_subparsers(dest='action', required=True)
    for action in ('add-tasks', 'dispatch', 'claim', 'complete', 'fail', 'block', 'ask',
                   'answer', 'retry', 'archive', 'lock-project', 'set-session-status'):
        p = sub.add_parser(action)
        p.add_argument('session')
        if action in {'claim', 'complete', 'fail', 'block', 'ask', 'retry'}:
            p.add_argument('task')
        if action == 'claim':
            p.add_argument('--owner', required=True)
        if action in {'claim', 'dispatch', 'lock-project'}:
            p.add_argument('--ttl', type=float, default=TTL, help='stale age in seconds (default 7200)')
        if action in {'claim', 'dispatch'}:
            p.add_argument('--reclaim-stale', action='store_true')
        if action in {'claim', 'lock-project'}:
            p.add_argument('--takeover', action='store_true')
        if action == 'lock-project':
            p.add_argument('path')
        if action in {'complete', 'fail', 'block', 'ask'}:
            p.add_argument('--token', required=True)
            p.add_argument('--text', default='')
        if action == 'complete':
            p.add_argument('--files', nargs='*', default=[])
        if action == 'ask':
            p.add_argument('--context', default='')
        if action == 'answer':
            p.add_argument('question')
            p.add_argument('--text', required=True)
        if action == 'add-tasks':
            p.add_argument('file', help='JSON object with a tasks array; use - for stdin')
        if action == 'set-session-status':
            p.add_argument('status', choices=['active', 'derive', 'completed', 'incomplete', 'failed', 'cancelled'])
    args = vars(parser.parse_args())
    root, sid, action = args.pop('sessions_dir'), args.pop('session'), args.pop('action')
    try:
        if action == 'add-tasks':
            import sys
            source = args.pop('file')
            args['tasks'] = json.loads(sys.stdin.read() if source == '-' else Path(source).read_text())['tasks']
        print(json.dumps(change(root, sid, action, **args), indent=2))
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(1, f'ERROR: {exc}\n')


if __name__ == '__main__':
    main()
