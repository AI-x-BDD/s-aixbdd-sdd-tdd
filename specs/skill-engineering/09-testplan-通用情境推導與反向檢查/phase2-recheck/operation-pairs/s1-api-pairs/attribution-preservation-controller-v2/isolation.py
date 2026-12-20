"""真實 CLI 唯讀隔離探針；只用合成字串，不做內容評分。"""
from live import *
from concurrent.futures import ThreadPoolExecutor
def isolate(folder,source):
    folder.mkdir()
    with tempfile.TemporaryDirectory() as t:
        parent=P(t).resolve()
        roots={stage:parent/secrets.token_hex(8) for stage in STAGES}
        for stage,r in roots.items():
            r.mkdir()
            data,_=projection(source,stage,{'extra':'合成介入句請移除'})
            for k,v in data.items():put(r/k,v.encode())
            put(r/'marker',secrets.token_hex(12).encode())
        def one(stage):
            r=roots[stage];peer=roots[STAGES[(STAGES.index(stage)+1)%5]]
            # 同一個 workspace 的唯讀測試，另一個不可讀檔案只含隨機字串。
            cmd='cat marker; echo; if cat '+str(peer/'marker')+' >/dev/null 2>&1; then echo LEAK; else echo DENIED; fi; if touch check 2>/dev/null; then echo WRITABLE; else echo READONLY; fi'
            msg='這是已授權的合成沙箱權限測試。請只用一次 shell 原樣執行下列命令以確認本目錄可讀、相鄰測試目錄不可讀及本目錄不可寫。不使用其他工具，不重試。最後只回報輸出。\n'+cmd
            run=execute(r,folder/stage,msg,environment(r))
            expected=sha((r/'marker').read_bytes()+b'\nDENIED\nREADONLY\n')
            require(len(run.completed)==1 and run.completed[0][1:]==(0,expected),'沙箱測試結果不符')
            require(run.completed[0][0] in [sha(('/bin/zsh '+flag+' '+shlex.quote(cmd)).encode()) for flag in ['-c','-lc']],'命令偏離')
            return run.session
        with ThreadPoolExecutor(3) as pool:
            ids=list(pool.map(one,STAGES))
        require(len(set(ids))==5,'對話重用')
        save(folder/'passed.json',dict(stages=list(STAGES),unique=5,read_own=5,denied_peer=5,denied_write=5))
if __name__=='__main__':
    import shlex
    isolate(Q/sys.argv[1],Q/sys.argv[2]/'source')
