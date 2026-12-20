from pathlib import Path
def edit(p,old,new):
    f=Path(p);s=f.read_text();assert old in s;f.write_text(s.replace(old,new))
edit('rpc.py','        try:l=self.inbox','        check(time.monotonic()<self.deadline,"timeout")\n        try:l=self.inbox')
edit('rpc.py',"if m.startswith(('codex/event/','item/reasoning','item/agentMessage/delta'))","if m.startswith(('item/reasoning','item/agentMessage/delta'))")
edit('rpc.py',"check(self.announced in", "check(meta['version']=='artifact_diag/0.179.0' and self.announced in")
edit('rpc.py',"active[key][2]=True","active[key][2]=True;active[key].append(reply)")
edit('rpc.py',"==[d['tool'],d['arguments'],True]","==[d['tool'],d['arguments'],True,d['contentItems'][0]['text']] and len(d['contentItems'])==1")
edit('trials.py','def perform(o,d,prompts):','def perform(o,d,prompts,guard=lambda:None,strict=False):')
edit('trials.py','ticket=v.release()','guard();ticket=v.release()')
edit('trials.py','            t=c.turn(msg,v.call,end-time.monotonic())',"""            record(o/'messages.jsonl',dict(index=i,hash=sha(msg.encode()),tools=sha(enc(ACT))))
            try:t=c.turn(msg,v.call,end-time.monotonic())
            except ValueError as e:
                if str(e)!='timeout':raise
                save(o/'timeout.json',dict(utc=utc(),stage=i))
                raise ValueError('timeout_unconfirmed_usage')
""")
edit('trials.py',"            v.complete(t)","""            v.valid()
            if i==0 and strict:
                got={(a['args']['document'],a['args']['page']) for a in logrows(v.path/'timeline.jsonl') if a['event']=='read_page'}
                check(all((k,n+1) in got for k,x in d.items() if k.startswith('project/specs/') or k.endswith(('SKILL.md','格式規範.md','draft.md')) for n in range(len(pages(x)))),'required_pages')
            v.complete(t)
            if time.monotonic()>=end and i<2:
                save(o/'timeout.json',dict(utc=utc(),stage=i,closed=True));break""")
edit('trials.py',"            check(time.monotonic()<end,'timeout')","""            if time.monotonic()>=end and i:
                save(o/'timeout.json',dict(utc=utc(),stage=i,closed=True));break
            check(time.monotonic()<end,'timeout')""")
edit('judge.py',"    with Client(o/'rpc',JT) as c:","    with Client(o/'rpc',JT) as c:\n        check(end>time.monotonic(),'timeout')")
