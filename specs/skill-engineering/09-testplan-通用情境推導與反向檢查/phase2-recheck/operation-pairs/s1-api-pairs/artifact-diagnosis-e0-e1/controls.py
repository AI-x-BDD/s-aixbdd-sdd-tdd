from batch import *
def work():
    data={}
    for name in ['synth01/actor','smoke01']:
        o=Q/name;tid,turns,events,calls=proof(o/'rpc')
        for x in calls.values():
            check(x.get('end') and x['reply'] is not None,'missing')
        data[name]=[len(turns),len(calls),recover(o)]
    for src in (Q/'probe01').iterdir():
        data[src.name]=get(src/'scope.json')
    for k in ['R','F','D','T','K']:
        o=Q/'cal02'/(k+'0')
        z=get(o/'release.json')
        m={key:(o/'docs'/key).read_text() for key in z['docs']}
        data[k]=[len(batches(m,1)),len(batches(m,2))]
    with tempfile.TemporaryDirectory() as tmp:
        r=P(tmp)
        import batch
        batch.R=r
        c=Budget(dict(R=100))
        c.begin(r/'a','R');c.begin(r/'b','R');c.finish(r/'a',dict(inputTokens=60,outputTokens=10,cachedInputTokens=50))
        check(c.used==70 and sum(c.running.values())==100 and c.pending['R']==8,'ledger')
        c.finish(r/'b',dict(inputTokens=65,outputTokens=2))
        c.used=199999999
        try:c.begin(r/'c','R')
        except ValueError as e:check(str(e)=='budget','cause')
        else:raise ValueError('over')
        data['ledger']=logrows(r/'ledger.jsonl')
    return data
if __name__=='__main__':save(Q/'controls.json',work())
