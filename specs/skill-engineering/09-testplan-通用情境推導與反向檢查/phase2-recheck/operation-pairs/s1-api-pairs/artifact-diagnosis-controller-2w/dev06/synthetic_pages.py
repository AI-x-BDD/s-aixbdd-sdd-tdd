"""只供 2H 回歸的虛構頁面、引用和回執。"""
from budget import *
JT=[tool('read_pages','合成頁',dict(index='integer')),tool('score','合成回執',dict(codes='string',report='string',refs='string'))]
FIELDS=dict(R='E1 E2 E3 E4 E5 E6',F='F1 F2 F3 F4 F5 F6',D='Q1 Q2 Q3 Q4 Q5 Q6 Q7 M1 M2',T='轉寫 正確決定落實',K='K1 K2')
def batches(m,n):
    return [[(k,i,x)] for k,v in m.items() for i,x in enumerate(pages(v),1)]
def body(group):return group[0][2]
def parse(m,s,a):
    refs=[]
    for col,k,x,_ in json.loads(a['refs']):
        check(col in FIELDS[s].split() and x and x in m[k],'reference')
        refs.append([col,k,x])
    return refs
def prompt(s,m,n,extra):return '合成頁面'+s+extra
def grade(o,s,m,n,extra='',end=float('inf')):
    groups=batches(m,n)
    for k,v in m.items():put(o/'docs'/k,v.encode())
    msg=prompt(s,m,n,extra)
    save(o/'release.json',dict(docs=stamp(o/'docs'),prompt=msg,pages=[[[k,i,sha(x.encode())] for k,i,x in g] for g in groups]))
    with Client(o/'rpc',JT) as client:
        client.stop_at=end
        def reply(thread,turn,key,op,a):
            if op=='read_pages':return body(groups[a['index']-1])
            check(op=='score','shape')
            save(o/'first.json',dict(args=a,call=key,thread=thread,turn=turn))
            return '已保存'
        t=client.turn(msg,reply)
        a=get(o/'first.json')['args']
        save(o/'checked.json',dict(usage=closed(o/'rpc',t),refs=parse(m,s,a),codes=a['codes']))
