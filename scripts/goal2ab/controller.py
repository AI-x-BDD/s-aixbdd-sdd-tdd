"""同一程序內的批次控制器。適配器只能同步交付，不可等待遠端回覆。"""
import hashlib
import json
import os
from threading import RLock
from typing import Protocol, Optional, List


class Adapter(Protocol):
    sent: Optional[List[tuple]]
    errors: frozenset

    def enter(self, event: tuple) -> Optional[str]:
        """立即交付。同步故障回傳分類，非同步故障呼叫 Batch.fail。"""
        ...

    def fragment(self, event: tuple) -> Optional[bytes]:
        ...

    def receipts(self) -> Optional[List[tuple]]:
        ...


def verdict(value):
    return '通過' if value is True else '失敗' if value is False else '不可判定'


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':')).encode() + b'\n'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify(path):
    try:
        rows = (path/'events').read_bytes().splitlines(keepends=True)
        head = ''
        for row in rows:
            previous, *_ = json.loads(row)
            if previous != head:
                return False
            head = digest(row)
        return bool(rows) and (path/'head').read_text() == head
    except (OSError, ValueError, TypeError):
        return False


class Batch:
    def __init__(self, path, plan, adapter: Adapter):
        self.lock = RLock()
        self.path = path
        self.adapter = adapter
        self.plan = encode(plan)
        self.size = plan['size']
        self.tools = tuple(plan['tools'])
        self.first = None
        self.notify = lambda: None
        self.states = {}
        self.tokens = {}
        self.keys = {}
        self.results = {}
        self.expected = []
        self.head = ''
        path.mkdir(mode=0o700)
        (path/'events').touch(mode=0o600, exist_ok=False)
        self._record('freeze', digest(self.plan), self.size)

    def _record(self, *fields):
        # 每次交付前核對既有紀錄，遺失或中斷寫入均不得繼續。
        try:
            if self.head and (not verify(self.path) or
                              (self.path/'head').read_text() != self.head):
                raise OSError
            row = encode([self.head, *fields])
            with (self.path/'events').open('r+b') as log:
                log.seek(0, 2)
                log.write(row)
                log.flush()
                os.fsync(log.fileno())
            self.head = digest(row)
            with (self.path/'next').open('x') as out:
                out.write(self.head)
                out.flush()
                os.fsync(out.fileno())
            os.replace(self.path/'next', self.path/'head')
            return True
        except OSError:
            if self.first is None:
                self.first = 'storage'
                self.notify()
            return False

    def fail(self, code, i=None):
        with self.lock:
            allowed = ('isolation', 'drift', 'unknown', 'tool', 'counts', 'missing')
            safe = code if code in allowed or code in self.adapter.errors else 'unknown'
            if self.first:
                self._record('late', safe)
                return False
            self.first = safe
            self.tokens.clear()
            self.keys.clear()
            if i in self.states:
                self.results.setdefault(i, safe)
            self._record('stop', safe, i if i in self.states else None)
            if self.expected and i == self.expected[-1][0]:
                try:
                    fragment = self.adapter.fragment(self.expected[-1])
                    if fragment is not None:
                        self._record('fragment', len(fragment), digest(fragment))
                except Exception:
                    self._record('missing_fragment')
            self.notify()
            return True

    def compare(self, actual, expected):
        with self.lock:
            if actual != expected:
                self.fail('drift')
            return not self.first and self._record('equal', digest(encode(actual)))

    def check(self, plan):
        return self.compare(digest(encode(plan)), digest(self.plan))

    def dispatch(self, i):
        with self.lock:
            if self.first or type(i) is not int or not 0 <= i < self.size or i in self.states:
                return False
            self.states[i] = ('handshake', 0)
            return self.action('handshake', i) and self.action('warmup', i)

    def action(self, kind, i):
        with self.lock:
            if self.first or kind not in ('handshake', 'warmup') or self.states.get(i) != (kind, 0):
                return False
            self.states[i] = ('starting', 0)
            if not self._enter((i, kind, 0)):
                return False
            if kind == 'handshake':
                self.states[i] = ('warmup', 0)
            else:
                self._grant(i, 1)
            return True

    def _grant(self, i, turn):
        self.states[i] = ('ready', turn)
        self.tokens[i] = object()

    def ticket(self, i):
        with self.lock:
            return None if self.first else self.tokens.get(i)

    def send(self, token):
        with self.lock:
            if self.first or token is None:
                return False
            i = next((n for n, t in self.tokens.items() if t is token), None)
            if i is None:
                return False
            del self.tokens[i]
            turn = self.states[i][1]
            self.states[i] = ('waiting', turn)
            return self._enter((i, 'inference', turn))

    def _enter(self, event):
        if not self.audit() or self.first or not self._record('consume', event):
            return False
        self.expected.append(event)
        try:
            error = self.adapter.enter(event)
        except Exception:
            error = 'unknown'
        if error is not None:
            self.fail(error, event[0])
            return False
        return self.audit() and not self.first

    def pending(self, i, name):
        with self.lock:
            state, turn = self.states.get(i, ('', 0))
            if self.first or state != 'waiting' or turn > len(self.tools) or self.tools[turn-1] != name:
                return None
            self.states[i] = ('tool', turn)
            if self._record('pending', i, turn):
                key = object()
                self.keys[key] = (i, turn, name)
                return key

    def tool(self, key, success):
        with self.lock:
            if self.first or type(key) is not object or key not in self.keys:
                return False
            i, turn, name = self.keys.pop(key)
            if self.states.get(i) != ('tool', turn) or name != self.tools[turn-1]:
                return False
            if success is not True:
                self.fail('tool', i)
                return False
            if not self._record('tool_ok', i, turn):
                return False
            self._grant(i, turn+1)
            return True

    def finish(self, i, result):
        with self.lock:
            if self.first or self.states.get(i) != ('waiting', len(self.tools)+1):
                return False
            if result != 'complete':
                self.fail('unknown', i)
                return False
            if not self.audit() or not self._record('result', i, result):
                return False
            self.results[i] = result
            self.states[i] = ('done', 0)
            return True

    def _safe_events(self, events):
        return [event if event in self.expected else 'unexpected' for event in events]

    def audit(self):
        with self.lock:
            try:
                sent, received = self.adapter.sent, self.adapter.receipts()
            except Exception:
                sent = received = None
            if sent is None or received is None:
                self.fail('missing')
                return False
            if not self._record('counts', sent == self.expected, received == self.expected,
                                len(sent), len(received),
                                self._safe_events(sent), self._safe_events(received)):
                return False
            if sent != self.expected or received != self.expected:
                self.fail('counts')
                return False
            return True
