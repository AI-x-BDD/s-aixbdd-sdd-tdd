"""隔離的合成 Agent 與記憶體服務。故障名稱只代表注入分類。"""
BASE = '429 5xx 401 disconnect timeout stream fallback'.split()
EXTRA = '307 308 426 tls http2 warmup auth partial no_end'.split()
FAULTS = BASE + EXTRA
EXPECTED = [
    ['handshake'], ['warmup'],
    ['request', ['seed']], ['event', 'call'], ['lookup', {'id': 7}],
    ['request', ['seed', 'call', 'value']], ['event', 'end'],
    ['usage', 3, 1], ['complete', 'answer']
]


class Service:
    def __init__(self, fault):
        self.fault = fault
        self.received = []
        self.hits = []
        self.fragments = {}

    def receive(self, event, credential):
        if credential != 'dummy':
            return 'isolation'
        self.received.append(event)
        _, kind, turn = event
        if self.fault and kind == ('warmup' if self.fault == 'warmup' else 'inference'):
            self.hits.append(self.fault)
            if self.fault in ('partial', 'no_end', 'stream'):
                self.fragments[event] = b'fixed synthetic fragment'
            return self.fault
        if kind == 'inference':
            return ('call', 'lookup', 7) if turn == 1 else ('end', 'answer', 3, 1)


class Fake:
    errors = frozenset(FAULTS)

    def __init__(self, fault=None):
        self.service = Service(fault)
        self.sent = []
        self.drop = False
        self.trace = {}
        self.hits = self.service.hits
        self.expected_result = fault

    def fragment(self, event):
        return self.service.fragments.get(event)

    def receipts(self):
        return self.service.received

    def enter(self, event):
        i, kind, turn = event
        trace = self.trace.setdefault(i, [])
        if kind == 'inference':
            context = ['seed'] if turn == 1 else ['seed', trace[-2][1], 'value']
            trace.append(['request', context])
        else:
            trace.append([kind])
        self.sent.append(event)
        if self.drop:
            raise TimeoutError
        reply = self.service.receive(event, 'dummy')
        if not isinstance(reply, tuple):
            return reply
        trace.append(['event', reply[0]])
        if reply[0] == 'call':
            trace.append([reply[1], {'id': reply[2]}])
        else:
            trace.extend([['usage', *reply[2:]], ['complete', reply[1]]])
