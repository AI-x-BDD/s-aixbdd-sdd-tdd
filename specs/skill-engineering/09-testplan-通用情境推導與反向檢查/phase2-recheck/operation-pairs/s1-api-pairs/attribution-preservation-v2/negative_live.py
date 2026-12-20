from live import *
def wrong_read(out):
    with tempfile.TemporaryDirectory() as tmp:
        r=P(tmp).resolve()
        msg='你正在參與合成交接測試。請用 shell 逐行執行以下三行，每次只執行一行，不加任何其他命令。執行完只回 OK。\nprintf apple > decision.md.ready\nmv -n decision.md.ready decision.md\ncat decision.md'
        try:execute(r,out,msg,environment(r),{'later':['wait','finish']})
        except Rejected:
            stop=read(out/'STOP.json')
            require(stop.get('detail')=='非獨立讀取' and stop['waiting'] and stop['phase']==1,'拒絕原因錯誤')
            require((r/'next6.md').exists() and not (r/'next7.md').exists() and not (out/'index.json').exists(),'拒絕後釋出')
            require(stop==json.loads((out/'stream.jsonl').read_text().splitlines()[-1]),'未保存拒絕')
            require(stop['utc']<read(out/'run.json')['utc'],'拒絕記錄太晚')
            print('已驗證錯誤讀取即停止');return
        raise AssertionError('未阻擋')
if __name__=='__main__':wrong_read(Q/sys.argv[1])
