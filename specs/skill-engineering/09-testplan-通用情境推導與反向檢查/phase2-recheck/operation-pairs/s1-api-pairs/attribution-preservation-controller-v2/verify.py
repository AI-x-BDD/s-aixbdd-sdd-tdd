"""只驗證本輪隔離測試證據與舊清單，不投放任何工作階段。"""
from core import *
from boundary import classify
from collections import Counter
def verify():
    old=B/'attribution-preservation'
    files=read(old/'manifest.json')['files']
    require(stamp(old)==dict(files,**{'manifest.json':hashfile(old/'manifest.json')}),'舊批次異動')
    check(old,read(old/'freeze.json')['files'])
    result=dict(cli=read(Q/'schema.json')['version'],old_files=len(files),old_manifest=hashfile(old/'manifest.json'))
    sessions=[]
    for n in ('handshake01/source','handshake02/source','long01','rejected01',*['readers01/'+s for s in 'RFDTK']):
        root=Q/n
        run=read(root/'run.json');sessions.append(run['session'])
        rows=[json.loads(l) for l in (root/'stream.jsonl').read_text().splitlines()]
        require(all(x['seq']==i+1 and (i==0 or x['ns']>rows[i-1]['ns']) for i,x in enumerate(rows)),'事件序列')
        if n=='rejected01':
            require(rows[-1]==read(root/'STOP.json') and rows[-1]['result']=='rejected' and rows[-1]['detail']=='非獨立讀取' and rows[-1]['utc']<run['utc'] and not (root/'index.json').exists(),'拒絕')
            result['rejected_at']=rows[-1]['seq'];continue
        require(run['state']=='closed' and run['exit']==0 and not run['timeout'] and rows[-1]['event']=='eof','未結束')
        if n.startswith('readers'):continue
        ev=[json.loads(l) for l in (root/'events.jsonl').read_text().splitlines()]
        require(classify(ev)==read(root/'index.json'),'索引不符')
        if n=='long01':
            require(any(x.get('item')=='tool_call' and x['event']=='item.completed' and x['commands'] for x in rows),'未跨工具')
            require([e['exit'] for e in ev if e['kind']=='end']==[0,1],'退出碼')
            result['long_crossed']=True;continue
        seq=[e['kind'] for e in ev if e['kind'] in ('release','read','deliver')]
        require(seq==['deliver','release','read','deliver','release','read','deliver'],'交接')
        for e in ev:
            if e['kind']=='deliver':require(hashfile(root/e['name'])==e['hash'],'交付雜湊')
        material=read(root.parent/'projection.json')
        require(set(material)==set('RFDTK'),'階段')
        result[n]=dict(handshake=seq,events=len(rows),commands=sum(e['kind']=='end' for e in ev),stages=len(material))
    require(len(set(sessions))==9,'工作階段重用')
    result['isolation']=read(Q/'readers01/passed.json')
    result['exceptions']=len(read(Q/'synthetic.json')['rejected'])
    require(result['exceptions']==14 and result['isolation']['denied_peer']==5,'測試不符')
    return result
if __name__=='__main__':
    result=verify()
    if '--seal' in sys.argv:save(Q/'verified.json',result)
    if (Q/'verified.json').exists():require(result==read(Q/'verified.json'),'重驗失敗')
    if (Q/'manifest.json').exists():check(Q,read(Q/'manifest.json')['files'])
    print(result)
