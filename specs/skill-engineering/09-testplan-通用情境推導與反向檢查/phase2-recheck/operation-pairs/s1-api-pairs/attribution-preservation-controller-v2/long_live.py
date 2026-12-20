from live import *
def run(out):
    with tempfile.TemporaryDirectory() as t:
        r=P(t).resolve()
        s=execute(r,out,'請用 shell 僅執行一次 sleep 3，指定 yield_time_ms=250，之後以 write_stdin 等待同一命令完成。再用另一個 shell 單獨執行 false，預期退出碼 1，禁止重試。最後只回答完成。',environment(r),{'later':[]})
        log=[json.loads(l) for l in (out/'stream.jsonl').read_text().splitlines()]
        require([e['exit'] for e in s.w.events if e['kind']=='end']==[0,1],'命令退出狀態')
        print('跨工具命令',any(e.get('item')=='tool_call' and e['event']=='item.completed' and e['commands'] for e in log))
if __name__=='__main__':run(Q/sys.argv[1])
