from settings import *
from concurrent.futures import ThreadPoolExecutor
def probe(mode):
    out=ROOT/sys.argv[1]/mode;out.mkdir(parents=True)
    with tempfile.TemporaryDirectory() as t:
        base=P(t).resolve();r=base/'work';r.mkdir()
        a,e,c=cli(base,r)
        if mode=='metadata':a+=['--enable','executed_tool_call_metadata']
        save(out/'config.json',dict(c,metadata=mode=='metadata'))
        p=subprocess.run(a+['只用 shell 執行 sleep 4，yield_time_ms 設成 250，用 write_stdin 等待同一命令結束，不再執行其他命令，最後只說完成。'],env=e,cwd=r,capture_output=True,stdin=subprocess.DEVNULL,timeout=90)
        rows=[]
        for line in p.stdout.splitlines():
            x=json.loads(line);d=x.get('item',{})
            if d.get('type')=='reasoning':continue
            rows.append([x['type'],d.get('type'),d.get('tool'),d.get('id'),sorted(d),sorted(x)])
        save(out/'observed.json',dict(exit=p.returncode,events=rows))
        print(mode,rows,flush=True)
with ThreadPoolExecutor(2) as pool:list(pool.map(probe,['basic','metadata']))
