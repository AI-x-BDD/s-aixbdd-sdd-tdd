"""只投影明列的結構欄位。未確認值用 null。"""
from common import *

KINDS = {
    'usageLimitExceeded':'quota', 'quotaExceeded':'quota',
    'rateLimitExceeded':'rate_limit', 'unauthorized':'authentication',
    'authenticationFailed':'authentication', 'httpConnectionFailed':'http',
    'responseStreamConnectionFailed':'network', 'responseStreamDisconnected':'network',
    'responseTooManyFailedAttempts':'attempts', 'internalServerError':'server',
    'serverOverloaded':'overloaded', 'contextWindowExceeded':'context',
    'badRequest':'bad_request', 'sandboxError':'sandbox'
}
CODES = set('timeout server_eof crossed usage late_usage missing_usage turn_failed turn_start parallel_call incomplete_call binding outside_input ambiguous illegal unknown_tool query shape stage identity stale isolation unverified_warning thread_identity unexpected_request budget injected stopped'.split())
CODES.update(['batch disconnect','no reply','unverified new_event'])

def reason(exc):
    if isinstance(exc, BrokenPipeError):return 'broken_pipe'
    if isinstance(exc, InterruptedError):return 'controller_interrupt'
    if isinstance(exc, TimeoutError):return 'timeout'
    if isinstance(exc, ConnectionError):return 'disconnect'
    if isinstance(exc, ValueError) and len(exc.args)==1 and type(exc.args[0]) is str and exc.args[0] in CODES:
        return exc.args[0]
    return 'local_failure'

def obj(x):return x if type(x) is dict else {}
def integer(x,low=0,high=2**63-1):
    return x if type(x) is int and low<=x<=high else None

def rate(p):
    def window(w):
        w=obj(w)
        return dict(usedPercent=integer(w.get('usedPercent'),0,100),
                    resetsAt=integer(w.get('resetsAt'),0,253402300799),
                    windowDurationMins=integer(w.get('windowDurationMins'),1))
    limits=obj(p.get('rateLimits'))
    return {k:window(limits.get(k)) for k in ('primary','secondary')}

def failure(source,p,thread,turn,seq):
    t=obj(p.get('turn')) if source=='failed_turn' else {}
    e=obj(t.get('error') if t else p.get('error'))
    data=obj(e.get('data'))
    info=e.get('codexErrorInfo',data.get('codexErrorInfo'))
    detail={}
    if type(info) is dict and len(info)==1:
        info,detail=next(iter(info.items()))
    kind=KINDS.get(info,'unknown') if type(info) is str else 'unknown'
    http=integer(obj(detail).get('httpStatusCode',e.get('httpStatusCode',data.get('httpStatusCode'))),100,599)
    retry=p.get('willRetry',e.get('willRetry',data.get('willRetry')))
    def match(actual,want):
        if not want or type(actual) is not str or not actual:return None
        return actual==want
    return dict(source=source,seq=seq,kind=kind,http=http,
                willRetry=retry if type(retry) is bool else None,
                threadMatch=match(p.get('threadId',data.get('threadId')),thread),
                turnMatch=match(t.get('id',p.get('turnId',data.get('turnId'))),turn))

FIELDS=('inputTokens','outputTokens','cachedInputTokens','reasoningOutputTokens','totalTokens')
ZERO=dict.fromkeys(FIELDS,0)
def tokens(raw):
    raw=obj(raw)
    v={k:integer(raw.get(k)) for k in FIELDS}
    i,o,c,r,n=v.values()
    check(None not in (i,o,c,n) and i+o==n and c<=i and
          ('reasoningOutputTokens' not in raw or r is not None and r<=o),'usage')
    return v

def delta(v,base):
    d={k:v[k]-base[k] if v[k]!=None and base[k]!=None else None for k in FIELDS}
    check(all(x is None or x>=0 for x in d.values()) and d['cachedInputTokens']<=d['inputTokens']
          and (d['reasoningOutputTokens'] or 0)<=d['outputTokens'],'usage')
    return d

class Meter:
    def __init__(self,base):
        self.base=self.latest=base
        self.count=self.same=self.duplicates=self.activity=self.progress=0
        self.seen=set()
        self.totals=set()
        self.observed=None
        self.reasoning=base['reasoningOutputTokens']

    def observe(self,u,seq):
        v=tokens(u['total'])
        check(v['outputTokens']>0,'usage')
        last=tokens(u['last']) if 'last' in u else None
        if last:delta(v,last)
        self.observed=v
        delta(v,self.latest)
        if v['reasoningOutputTokens'] is not None:
            check(self.reasoning is None or v['reasoningOutputTokens']>=self.reasoning,'usage')
            self.reasoning=v['reasoningOutputTokens']
        if v['totalTokens']>self.latest['totalTokens']:self.progress=seq
        key=tuple(v.values())
        full=(key,tuple(last.values()) if last else None,integer(u.get('modelContextWindow')))
        self.same+=key in self.totals
        self.duplicates+=full in self.seen
        self.totals.add(key)
        self.seen.add(full)
        self.latest=v
        return dict(total={k:x for k,x in v.items() if x is not None},**({'last':{k:x for k,x in last.items() if x is not None}} if last else {}),modelContextWindow=full[-1])

    def summary(self,closed=False):
        if closed:
            check(self.count,'missing_usage')
            check(self.progress>self.activity,'late_usage')
        return dict(notifications=self.count,sameTotal=self.same,duplicates=self.duplicates,
                    lastActivity=self.activity,lastAdvance=self.progress,lastObservation=self.observed,
                    priorClosed=self.base,unknownTail=not closed,
                    cost=delta(self.latest,self.base) if closed else None)
