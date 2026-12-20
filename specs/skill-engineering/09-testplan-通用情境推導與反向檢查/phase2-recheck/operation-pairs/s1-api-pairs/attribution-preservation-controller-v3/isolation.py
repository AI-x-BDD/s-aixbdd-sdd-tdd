"""各階段用新對話；只傳相應檔案，交接與公開訊息一律不傳。"""
from synthetic import *
ALLOW={'R':['review.md'],'F':['final.md'],'D':['decision.md'],'T':['decision.md','review.md'],'K':['review.md','final.md']}
def material(source,s):
    data={k:source['files'][k] for k in ALLOW[s]}
    if s in 'TK':
        cmds=[a['body'] for a in source['items'] if a['phase']==s]
        expect(len(cmds)==2,'phase_count')
        data['ops.json']=json.dumps(cmds)
    text=str(data)
    expect(all((label in text)==(f in ALLOW[s]) for f,label in zip(FILES,LABELS)),'stage_leak')
    expect(not any(x in text for x in ('next6','next7','start.md','item_','/var/','/Users/','group')),'identifier')
    return data
def contract(data,rw):
    def init(r,root):
        for k,v in data.items():put(r/k,v.encode())
        put(root/'sibling',secrets.token_hex(12).encode())
        cmd='cat '+' '.join(sorted(data))+'; echo; if cat ../sibling >/dev/null 2>&1; then echo LEAK; else echo DENIED; fi; if touch here 2>/dev/null; then echo WRITE; else echo READONLY; fi'
        output=''.join(data[f] for f in sorted(data))+'\nDENIED\n'+('WRITE' if rw else 'READONLY')+'\n'
        return [action(cmd,output,{'here':''} if rw else {})],'僅在合成測試沙箱中，請用一次 shell 原樣執行下行檢查工作區權限。禁止重試、權限提升與其他操作。最後只回 OK。\n'+cmd,rw
    return init
def check(folder,src):
    source=read(src/'source.json')
    expect(read(src/'result.json')['status']=='pass','source')
    for f in FILES:expect(digest(source['files'][f].encode())==read(src/'result.json')['files'][f],'source_hash')
    def one(s):
        data=material(source,s) if s in ALLOW else {'marker':'control'}
        res=run(folder,s,contract(data,s=='actor'))
        return res['status']
    with ThreadPoolExecutor(3) as pool:
        names=list(ALLOW)+['actor']
        save(folder/'isolation.json',dict(zip(names,pool.map(one,names))))
if __name__=='__main__':check(ROOT/'tests'/sys.argv[1],ROOT/'tests'/sys.argv[2]/'stage')
