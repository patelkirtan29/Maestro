"""Session state tests own all files and child processes in temporary directories."""
import json
import multiprocessing as mp
from pathlib import Path
import tempfile
import subprocess
import sys
import unittest
from unittest.mock import patch

import session_state as state


def concurrent_write(root, task, token, barrier, question=False):
    barrier.wait(timeout=20)
    state.change(Path(root), 'one', 'ask' if question else 'complete',
                 task=task, token=token, text='result')


def interrupted_write(path, ready):
    def stop_before_replace(*args):
        ready.set()
        import signal
        signal.pause()
    with state.locked(Path(path).parent.parent):
        with patch.object(state.os, 'replace', stop_before_replace):
            state.atomic_write(Path(path), {'new': True})


class SessionStateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "sessions"
        self.root.mkdir()
        self.project = str(self.root / 'project')
        self.init('one')
        self.call('add-tasks', tasks=[{'id': str(i), 'project': 'demo',
                  'project_path': self.project, 'role': 'frontend' if i % 2 else 'backend',
                  'description': 'work'} for i in range(20)])

    def init(self, sid):
        (self.root / sid).mkdir()
        state.initialize(self.root, {'id': sid, 'status': 'active', 'created_at': 'now',
                                    'projects': [{'name': 'demo', 'path': self.project}]})

    def call(self, action, **kw):
        return state.change(self.root, 'one', action, **kw)

    def claim(self, task='0', **kw):
        return self.call('claim', task=task, owner='worker', **kw)['claim_token']

    def read(self, name):
        return json.loads((self.root / 'one' / (name + '.json')).read_text())

    def children(self, jobs):
        for p in jobs:
            p.start()
            self.addCleanup(self.stop, p)
        for p in jobs:
            p.join(30)
            self.assertEqual(p.exitcode, 0)

    @staticmethod
    def stop(p):
        if p.is_alive():
            p.kill()
        p.join(10)
        p.close()

    def test_twenty_concurrent_completes(self):
        tokens = [self.claim(str(i)) for i in range(20)]
        barrier = mp.Barrier(20)
        self.children([mp.Process(target=concurrent_write,
                       args=(str(self.root), str(i), tokens[i], barrier)) for i in range(20)])
        self.assertTrue(all(t['status'] == 'completed' for t in self.read('tasks')['tasks']))

    def test_question_and_complete_persist(self):
        a, b = self.claim('0'), self.claim('1')
        barrier = mp.Barrier(2)
        self.children([mp.Process(target=concurrent_write, args=(str(self.root), '0', a, barrier, True)),
                       mp.Process(target=concurrent_write, args=(str(self.root), '1', b, barrier))])
        self.assertEqual(len(self.read('qa')['questions']), 1)
        self.assertEqual(self.read('tasks')['tasks'][1]['status'], 'completed')

    def test_killed_writer_preserves_json(self):
        path = self.root / 'one' / 'tasks.json'
        before = json.loads(path.read_text())
        ready = mp.Event()
        p = mp.Process(target=interrupted_write, args=(str(path), ready))
        p.start()
        self.addCleanup(self.stop, p)
        self.assertTrue(ready.wait(20))
        p.kill()
        p.join(10)
        self.assertEqual(json.loads(path.read_text()), before)
        self.claim()  # no held lock survives the writer

    def test_fresh_claim_excluded_and_not_reclaimable(self):
        self.claim(now=100)
        selected = self.call('dispatch', now=101, reclaim_stale=True)
        self.assertNotIn('0', [t['id'] for g in selected['groups'] for t in g['tasks']])
        with self.assertRaises(ValueError):
            self.claim(now=101, reclaim_stale=True)

    def test_stale_claim_requires_explicit_takeover_and_fences_old_worker(self):
        old = self.claim(now=100)
        with self.assertRaises(ValueError):
            self.claim(now=7401)
        new = self.claim(now=7401, reclaim_stale=True)
        with self.assertRaises(ValueError):
            self.call('complete', task='0', token=old)
        self.call('complete', task='0', token=new)

    def test_failed_task_prevents_completed_session(self):
        self.call('fail', task='0', token=self.claim())
        result = self.call('set-session-status', status='completed')
        self.assertEqual(result['status'], 'failed')
        self.assertEqual(self.read('manifest')['status'], 'failed')
        self.assertEqual(json.loads((self.root / 'index.json').read_text())['sessions'][0]['status'], 'failed')

    def test_mixed_roles_all_dispatched(self):
        result = self.call('dispatch')
        self.assertEqual(len(result['groups']), 2)
        self.assertEqual(sorted(t['id'] for g in result['groups'] for t in g['tasks']),
                         sorted(str(i) for i in range(20)))
        self.assertEqual(result['undispatched'], [])

    def test_canonical_project_conflict_names_holder(self):
        self.call('lock-project', path=self.project, now=100)
        self.init('two')
        with self.assertRaisesRegex(ValueError, 'one'):
            state.change(self.root, 'two', 'lock-project', path=self.project + '/../project', now=101)

    def test_stale_project_explicit_takeover(self):
        self.call('lock-project', path=self.project, now=100)
        self.init('two')
        with self.assertRaises(ValueError):
            state.change(self.root, 'two', 'lock-project', path=self.project, now=7401)
        state.change(self.root, 'two', 'lock-project', path=self.project, now=7401, takeover=True)
        with self.assertRaises(ValueError):
            self.claim(now=7402)

    def test_end_releases_project_lock(self):
        self.call('lock-project', path=self.project)
        self.call('set-session-status', status='derive')
        self.init('two')
        state.change(self.root, 'two', 'lock-project', path=self.project)

    def test_ended_holder_explicit_takeover(self):
        self.call('lock-project', path=self.project)
        # Model a death between publishing terminal manifest and releasing leases.
        manifest = self.read('manifest')
        manifest['status'] = 'incomplete'
        state.atomic_write(self.root / 'one' / 'manifest.json', manifest)
        self.init('two')
        with self.assertRaises(ValueError):
            state.change(self.root, 'two', 'lock-project', path=self.project)
        state.change(self.root, 'two', 'lock-project', path=self.project, takeover=True)

    def test_active_claim_prevents_finalization(self):
        self.claim()
        with self.assertRaises(ValueError):
            self.call('set-session-status', status='derive')

    def test_claim_logs_session_link(self):
        self.claim()
        record = json.loads((self.root.parent / 'agent_log.jsonl').read_text())
        self.assertEqual((record['event'], record['session_id']), ('describe', 'one'))

    def dep_session(self, sid, specs):
        self.init(sid)
        state.change(self.root, sid, 'add-tasks', tasks=[
            {'id': i, 'project': 'demo', 'project_path': self.project, 'role': 'backend',
             'description': 'work', 'depends_on': deps} for i, deps in specs])
        return lambda action, **kw: state.change(self.root, sid, action, **kw)

    def test_dependent_waits_for_prerequisite_completion(self):
        call = self.dep_session('deps', [('a', []), ('b', ['a'])])
        first = call('dispatch')
        self.assertEqual([t['id'] for g in first['groups'] for t in g['tasks']], ['a'])
        self.assertEqual([w['id'] for w in first['waiting']], ['b'])
        self.assertIn('dispatch again', first['next'])
        with self.assertRaises(ValueError):
            call('claim', task='b', owner='w')
        token = call('claim', task='a', owner='w')['claim_token']
        self.assertEqual(call('dispatch')['groups'], [])
        call('complete', task='a', token=token)
        second = call('dispatch')
        self.assertEqual([t['id'] for g in second['groups'] for t in g['tasks']], ['b'])
        self.assertEqual((second['waiting'], second['blocked']), ([], []))

    def test_failed_prerequisite_reports_dependents_blocked(self):
        call = self.dep_session('deps', [('a', []), ('b', ['a']), ('c', ['b'])])
        call('fail', task='a', token=call('claim', task='a', owner='w')['claim_token'])
        result = call('dispatch')
        self.assertEqual(result['groups'], [])
        self.assertEqual([b['id'] for b in result['blocked']], ['b', 'c'])
        self.assertEqual(result['waiting'], [])
        self.assertEqual(result['blocked'][0]['reason'], 'blocked by a')
        self.assertIn('retry', result['next'])

    def test_add_tasks_rejects_bad_dependencies_without_mutation(self):
        before = self.read('tasks')
        def task(i, deps):
            return {'id': i, 'project': 'demo', 'project_path': self.project,
                    'role': 'backend', 'description': 'w', 'depends_on': deps}
        for tasks, message in [
                ([task('x', ['nope'])], 'unknown'),
                ([task('x', ['x'])], 'itself'),
                ([task('x', ['y']), task('y', ['z']), task('z', ['x'])], 'x -> y -> z -> x'),
                ([task('x', ['0']), task('0b', ['x'])], None)]:
            if message is None:
                self.call('add-tasks', tasks=tasks)
                continue
            with self.assertRaisesRegex(ValueError, message):
                self.call('add-tasks', tasks=tasks)
        self.assertEqual([t['id'] for t in self.read('tasks')['tasks'][-2:]], ['x', '0b'])
        self.assertNotIn('y', [t['id'] for t in self.read('tasks')['tasks']])
        self.assertEqual(before['tasks'], self.read('tasks')['tasks'][:20])

    def test_dependency_blocked_task_never_derives_completed(self):
        call = self.dep_session('deps', [('a', []), ('b', ['a'])])
        call('complete', task='a', token=call('claim', task='a', owner='w')['claim_token'])
        self.assertNotEqual(call('set-session-status', status='derive')['status'], 'completed')
        call2 = self.dep_session('deps2', [('a', []), ('b', ['a'])])
        call2('fail', task='a', token=call2('claim', task='a', owner='w')['claim_token'])
        self.assertEqual(call2('set-session-status', status='derive')['status'], 'failed')

    def test_add_tasks_rejects_duplicate_without_mutation(self):
        before = self.read('tasks')
        with self.assertRaises(ValueError):
            self.call('add-tasks', tasks=[before['tasks'][0]])
        self.assertEqual(self.read('tasks'), before)

    def test_lock_reactivates_resumed_holder(self):
        self.call('set-session-status', status='derive')
        self.call('lock-project', path=self.project)
        self.init('two')
        with self.assertRaises(ValueError):
            state.change(self.root, 'two', 'lock-project', path=self.project, takeover=True)

    def test_cli_claim_complete_and_dispatch(self):
        base = [sys.executable, str(Path(state.__file__)), '--sessions-dir', str(self.root)]
        claim = subprocess.run(base + ['claim', 'one', '0', '--owner', 'cli-worker'],
                               capture_output=True, text=True, timeout=20, check=True)
        token = json.loads(claim.stdout)['claim_token']
        subprocess.run(base + ['complete', 'one', '0', '--token', token, '--text', 'done'],
                       capture_output=True, text=True, timeout=20, check=True)
        result = subprocess.run(base + ['dispatch', 'one'], capture_output=True,
                                text=True, timeout=20, check=True)
        self.assertEqual(sum(len(g['tasks']) for g in json.loads(result.stdout)['groups']), 19)

    def test_archive_refuses_active_and_preserves_completed_files(self):
        with self.assertRaises(ValueError):
            self.call('archive')
        for i in range(20):
            self.call('complete', task=str(i), token=self.claim(str(i)))
        self.call('set-session-status', status='derive')
        result = self.call('archive')
        self.assertFalse((self.root / 'one').exists())
        self.assertEqual(len(json.loads((Path(result['archived']) / 'tasks.json').read_text())['tasks']), 20)
        self.assertEqual(json.loads((self.root / 'index.json').read_text())['sessions'], [])

    def test_answer_unblocks_only_after_all_answers(self):
        token = self.claim()
        q = self.call('ask', task='0', token=token, text='why?')
        self.call('answer', question=q['id'], text='because')
        self.assertEqual(self.read('tasks')['tasks'][0]['status'], 'pending')


if __name__ == '__main__':
    unittest.main()
