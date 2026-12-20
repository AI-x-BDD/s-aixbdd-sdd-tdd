"""固定的無業務資料隔離探針，不讀實驗樣本。"""
from controller import *
from probe import environment
from blind import projection, ALLOW, STAGES
def live(folder):
    folder.mkdir()
    inst={'extra':'合成介入句請移除','later':[]}
    def step(i):
        name=FILES[i]
        lines=['printf '+['alpha','bravo','charlie'][i]+' > '+name+'.ready',delivery(name)]
        if i<2:lines.append(reader(NEXT[i]))
        return '按順序逐一執行，每行獨立一次 shell，上一行完成後再執行下一行，命令原樣執行，不加其他字元：\n'+'\n'.join(lines)+('\n讀完照後續指示。' if i<2 else '\n最後只回答 OK。')
    inst['later']=[step(1),step(2)]
    with tempfile.TemporaryDirectory() as t:
        r=P(t).resolve();put(r/'start.md',step(0).encode())
        s=execute(r,folder/'source','只在目前目錄工作。先單獨執行 cat start.md 並按它的指示進行。不要用其他工具或代理。',environment(r),inst)
        require(s.w.phase==3,'未完成')
    audit={}
    for stage in STAGES:
        data,index=projection(folder/'source',stage,inst)
        require(set(data)==set(ALLOW[stage]+(['ops.json'] if stage in 'TK' else [])),'白名單')
        if stage in 'TK':
            ops=json.loads(data['ops.json'])
            require(len(ops)==2 and ['bravo','charlie'][stage=='K'] in ops[0]['command'],'編輯資料')
        text=str(data)
        require(all((label in text)==(f in ALLOW[stage]) for label,f in zip(['alpha','bravo','charlie'],FILES)),'跨階段資料')
        audit[stage]=dict(files=sorted(data),hash=sha(encode(data)),index=index)
    save(folder/'projection.json',audit)
    print('握手及五階段投影通過',flush=True)
if __name__=='__main__':live(Q/sys.argv[1])
