"""只執行合成契約，不提供真實入口。"""
import json
import re
import hashlib
import socket
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from controller import Batch, verify, verdict
from gate import evaluate, KEYS
from simulation import Fake, EXPECTED, FAULTS

if len(sys.argv) != 2 or not re.fullmatch('[a-zA-Z0-9_-]+', sys.argv[1]):
    raise SystemExit('請指定新驗收名稱')
ROOT = HERE / 'evidence' / sys.argv.pop(1)
ROOT.mkdir(parents=True)
PLAN = dict(size=2, variable='fixture', isolation='fresh', tools=['lookup'])


SOURCES = ['controller.py', 'acceptance.py', 'simulation.py', 'gate.py', 'offline.sh']


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, data):
    with (ROOT/name).open('x') as out:
        json.dump(data, out, ensure_ascii=False, indent=2, sort_keys=True)
        out.write('\n')


def build():
    script = """
import hashlib, json, marshal, sys
from pathlib import Path
hashes = {}
for name in sys.argv[1:]:
    source = Path(name).read_bytes()
    if name.endswith('.py'):
        source = marshal.dumps(compile(source, name, 'exec'))
    hashes[name] = hashlib.sha256(source).hexdigest()
print(json.dumps(hashes))
"""
    return json.loads(subprocess.check_output(
        [sys.executable, '-B', '-I', '-S', '-c', script, *SOURCES], cwd=HERE))


FROZEN = {name: fingerprint(HERE/name) for name in SOURCES}
save('freeze.json', dict(plan=PLAN, files=FROZEN, python=sys.version_info[:3],
                         differences=[], expected=EXPECTED, faults=FAULTS,
                         route='memory', network='deny', agent='synthetic'))


class Contract(unittest.TestCase):
    def start(self, name, fault=None):
        self.agent = Fake(fault)
        self.path = ROOT / name
        self.batch = Batch(self.path, PLAN, self.agent)
        return self.batch

    def test_Z02_build(self):
        first, second = build(), build()
        save('build.json', [first, second])
        self.assertEqual(first, second)

    def test_Z14_gate(self):
        rows = {k: [True] for k in KEYS}
        self.assertFalse(evaluate(rows, {})['eligible'])
        self.assertTrue(evaluate(rows, rows)['eligible'])
        self.assertFalse(evaluate(rows, dict(rows, Z14=[True, None]))['eligible'])
        self.assertFalse(evaluate(rows, dict(rows, Z05=[False, None]))['eligible'])
        normal = Fake()
        fault = Fake('timeout')
        for endpoint in (normal, fault):
            endpoint.enter((0, 'handshake', 0))
            endpoint.enter((0, 'warmup', 0))
            endpoint.enter((0, 'inference', 1))
        self.assertEqual(normal.sent, fault.sent)
        self.assertEqual(normal.receipts(), fault.receipts())
        self.assertEqual(normal.trace[0][:3], fault.trace[0])
        self.assertEqual(type(normal.service), type(fault.service))

    def test_Z01_freeze(self):
        b = self.start('freeze')
        self.assertRaises(FileExistsError, Batch, self.path, PLAN, Fake())
        self.assertFalse(b.check(dict(PLAN, size=1)))
        self.assertFalse(b.dispatch(0))
        self.assertEqual(b.size, 2)

    def test_Z03_network(self):
        b = self.start('network')
        with self.assertRaises(PermissionError):
            with socket.socket() as sock:
                sock.bind(('127.0.0.1', 0))
        b.fail('isolation')
        self.assertFalse(b.dispatch(0))
        self.assertEqual(self.agent.sent, [])

    def test_Z04_Z10_normal(self):
        b = self.start('normal')
        for i in range(2):
            self.assertTrue(b.dispatch(i))
            self.assertTrue(b.send(b.ticket(i)))
            key = b.pending(i, 'lookup')
            self.assertTrue(b.tool(key, True))
            self.assertFalse(b.tool(key, True))
            self.assertTrue(b.send(b.ticket(i)))
            self.assertTrue(b.finish(i, 'complete'))
            self.assertFalse(b.dispatch(i))
            self.assertTrue(b.compare(self.agent.trace[i], EXPECTED))
        self.assertTrue(b.audit())
        self.assertTrue(verify(self.path))
        save('trace.json', self.agent.trace)
        b = self.start('drift')
        self.assertFalse(b.compare(EXPECTED[:-1], EXPECTED))
        self.assertFalse(b.dispatch(0))

    def test_Z05_Z06_Z07_Z08_Z09(self):
        for fault in FAULTS:
            with self.subTest(fault=fault):
                b = self.start(fault, fault)
                blocked = []
                def notify():
                    blocked.extend([b.dispatch(1), b.send(b.ticket(0))])
                    for action in ('retry', 'reconnect', 'fallback', 'rebuild'):
                        blocked.append(b.action(action, 0))
                b.notify = notify
                if b.dispatch(0):
                    b.send(b.ticket(0))
                self.assertEqual(b.first, fault)
                self.assertEqual(blocked, [False] * 6)
                self.assertEqual(self.agent.hits, [fault])
                self.assertFalse(b.finish(0, 'complete'))
                self.assertEqual(b.results[0], self.agent.expected_result)
                self.assertEqual(len(self.agent.sent), 2 if fault == 'warmup' else 3)
                self.assertTrue(b.audit())
                self.assertTrue(verify(self.path))

    def test_Z10_replay(self):
        b = self.start('replay')
        b.dispatch(0)
        token = b.ticket(0)
        self.assertTrue(b.send(token))
        self.assertFalse(b.send(token))
        key = b.pending(0, 'lookup')
        other = self.start('other')
        other.dispatch(0)
        other.send(other.ticket(0))
        other.pending(0, 'lookup')
        self.assertFalse(other.tool(key, True))
        self.assertFalse(b.tool(key, False))
        self.assertFalse(b.tool(key, True))
        self.assertFalse(b.dispatch(1))

    def test_Z09_Z11_live(self):
        b = self.start('live')
        b.dispatch(0)
        b.dispatch(1)
        active = b.ticket(1)
        b.send(b.ticket(0))
        key = b.pending(0, 'lookup')
        b.fail('disconnect', 0)
        self.assertFalse(b.send(active))
        self.assertFalse(b.tool(key, True))
        self.assertTrue(b.audit())
        self.assertEqual(len(self.agent.sent), 5)

    def test_Z10_forged(self):
        b = self.start('forged')
        b.dispatch(0)
        self.assertFalse(b.send((b, 0, 1)))
        self.assertFalse(b.send((0,)))
        self.assertTrue(b.send(b.ticket(0)))
        key = b.pending(0, 'lookup')
        self.assertFalse(b.tool((b, 0, 1, 'lookup'), True))
        self.assertTrue(b.tool(key, True))

    def test_Z11_race(self):
        b = self.start('race')
        b.dispatch(0)
        token = b.ticket(0)
        def race(fn, args):
            barrier = Barrier(2)
            def worker(arg):
                barrier.wait(timeout=5)
                return fn(arg)
            with ThreadPoolExecutor(2) as pool:
                return list(pool.map(worker, args))
        self.assertEqual(sum(race(b.send, [token]*2)), 1)
        self.assertEqual(sum(race(b.fail, ['timeout', 'disconnect'])), 1)
        self.assertFalse(b.finish(0, 'complete'))
        self.assertFalse(b.dispatch(1))
        self.assertEqual(len(self.agent.sent), 3)
        self.assertEqual((self.path/'events').read_text().count('"stop"'), 1)

    def test_Z12_observers(self):
        for mode in ('missing', 'bypass', 'lost'):
            b = self.start(mode)
            b.dispatch(0)
            if mode == 'missing':
                self.agent.sent = None
            elif mode == 'bypass':
                self.agent.enter((0, 'inference', 1))
            else:
                self.agent.service.received.pop()
            self.assertFalse(b.audit())
            self.assertFalse(b.dispatch(1))
        self.assertEqual(verdict(None), '不可判定')
        self.assertEqual(verdict(False), '失敗')

    def test_Z12_unknown(self):
        b = self.start('unknown')
        b.dispatch(0)
        self.agent.drop = True
        self.assertFalse(b.send(b.ticket(0)))
        self.assertEqual(b.first, 'unknown')
        self.assertFalse(b.dispatch(1))
        self.assertFalse(b.audit())
        self.assertEqual((len(self.agent.sent), len(self.agent.receipts())), (3, 2))

    def test_Z13_partial(self):
        b = self.start('first', 'partial')
        b.dispatch(0)
        b.send(b.ticket(0))
        b.fail('timeout', 0)
        self.assertFalse(b.finish(0, 'complete'))
        self.assertEqual(b.results[0], 'partial')
        self.assertIn('fragment', (self.path/'events').read_text())

    def test_Z13_storage(self):
        b = self.start('storage')
        b.dispatch(0)
        b.fail('synthetic-secret')
        self.assertNotIn('synthetic-secret', (self.path/'events').read_text())
        self.assertTrue(verify(self.path))
        b = self.start('loss')
        b.dispatch(0)
        (self.path/'events').rename(self.path/'preserved')
        self.assertFalse(b.send(b.ticket(0)))
        self.assertEqual(len(self.agent.sent), 2)
        self.assertFalse(verify(self.path))


if __name__ == '__main__':
    import io
    stream = io.StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Contract)
    names = [test._testMethodName for test in suite]
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    failed = {getattr(test, 'test_case', test)._testMethodName
              for test, _ in result.errors + result.failures}
    rows = {k: [] for k in KEYS}
    for name in names:
        for k in KEYS:
            if k in name:
                rows[k].append(name not in failed)
    rows['Z01'].append(FROZEN == {n: fingerprint(HERE/n) for n in SOURCES})
    rows['Z13'].append(all(verify(d) for d in ROOT.iterdir()
                           if d.is_dir() and d.name != 'loss'))
    report = evaluate(rows, {})
    report['tests'] = {name: name not in failed for name in names}
    report['columns'] = ['框架模擬', '實際適配器']
    save('report.json', report)
    save('manifest.json', {str(f.relative_to(ROOT)): fingerprint(f)
                           for f in ROOT.glob('**/*') if f.is_file()})
    print(result.testsRun, 'tests', sorted(failed), 'eligible=', report['eligible'])
    sys.exit(int(not result.wasSuccessful() or any(v[0] != '通過' for v in report['matrix'].values())))
