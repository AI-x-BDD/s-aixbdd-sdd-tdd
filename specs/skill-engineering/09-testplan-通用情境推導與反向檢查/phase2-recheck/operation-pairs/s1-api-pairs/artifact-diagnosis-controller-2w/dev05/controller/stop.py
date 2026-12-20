from diagnostics import *
from contextvars import ContextVar

CURRENT=ContextVar('offline_batch',default=None)

class Batch:
    """位置按序執行。僅接收離線傳輸。"""
    def __init__(self,root,wire):
        self.root=root
        self.wire=wire
        self.first=None
        self.writeFailed=False
        self.sessions=self.writes=self.callbacks=0
        self.active=None
        self.claimed=False
        self.closed=[]
        self.partial=0
        self.sent=False
        self.attempted=False

    def guard(self):
        check(self.first is None,'stopped')

    def persist(self,path,data):
        try:save(path,data)
        except BaseException:self.writeFailed=True

    def stop(self,info):
        if self.first is not None:return
        self.first=info
        c=self.active
        if c:
            self.persist(c.out/'STOP.json',dict(reason=info,usage=c.meter.summary()))
        if self.root:
            self.persist(self.root/'STOP.json',dict(reason=info,diagnosticWriteFailed=self.writeFailed))
            self.persist(self.root/'settlement.json',dict(done=self.closed,priorClosed=self.partial,
                lowerBound=sum(self.closed)+self.partial,unknownTail=self.sent,notSent=not self.attempted,
                diagnosticWriteFailed=self.writeFailed))

    def run(self,work):
        self.guard()
        check(not self.claimed,'reentry')
        self.claimed=True
        try:self.root.mkdir()
        except BaseException:raise ValueError('reentry') from None
        token=CURRENT.set(self)
        try:
            return work()
        except BaseException as err:
            self.stop(dict(source='batch',kind=reason(err)))
        finally:CURRENT.reset(token)
        raise ValueError('stopped') from None
