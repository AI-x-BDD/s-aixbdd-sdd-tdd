from livecheck import *
import shutil
target=R/'regression'/sys.argv[1];target.mkdir()
source=R/'mechanical'/sys.argv[2]/'S2'
def cut(o,seq):
    if seq==0:return
    o.mkdir()
    if seq==1:return
    shutil.copyfile(source/'start.json',o/'start.json')
    if seq==2:return
    events=logrows(source/'rpc/public.jsonl')
    first=next(x for x in events if x['method']=='item/tool/call')
    submit=next(x for x in events if x.get('params',{}).get('tool')=='submit')
    completed=next(x for x in events if x['method']=='turn/completed')
    until=[first['mono'],first['mono'],first['mono'],submit['mono'],submit['mono'],completed['mono']][seq-3]
    put(o/'rpc/public.jsonl',b''.join(json.dumps(x).encode()+b'\n' for x in events if x['mono']<=until))
    if seq>=4:shutil.copytree(source/'vault/rejections',o/'vault/rejections')
    if seq>=5:put(o/'rpc/sent.jsonl',(source/'rpc/sent.jsonl').read_bytes().splitlines(True)[0])
    if seq>=6:shutil.copyfile(source/'vault/decision.md',o/'vault/decision.md')
    if seq>=7:shutil.copyfile(source/'vault/decision.md.receipt',o/'vault/decision.md.receipt')
for i,k in enumerate(['unused','directory','start','received','classified','sent','sealed','receipt','turn']):
    o=target/k;cut(o,i);state=recover(o);check(state==('stop' if i else 'unused'),'unsafe')
    record(target/'checkpoints.jsonl',dict(name=k,state=state,files=stamp(o)))
check(recover(source)=='finished','completed')
b=R/'regression/b01';t=target/'locks';t.mkdir()
for n in ['actors','actors.json','R']:
    if (b/n).is_dir():shutil.copytree(b/n,t/n)
    else:shutil.copyfile(b/n,t/n)
# 原回歸刻意新增的篡改檔保留，另建僅含原鎖所列檔案的測試材料。
z=target/'prefix';z.mkdir();shutil.copytree(b/'actors',z/'actors');shutil.copyfile(b/'actors.json',z/'actors.json')
for k in get(b/'R.lock')['files']:put(z/'R'/k,(b/'R'/k).read_bytes())
try:chain(z,1)
except FileNotFoundError:pass
else:raise ValueError('prelock')
shutil.copyfile(b/'R.lock',z/'R.lock');check(chain(z,1)==digest(b/'R.lock'),'postlock')
shutil.copyfile(b/'R.lock',t/'R.lock')
try:chain(t,1)
except ValueError as e:check(str(e)=='chain','tamper')
else:raise ValueError('tampered')
save(target/'passed.json',dict(prelock='stop',postlock='verified',tamper='stop',completed='finished',utc=utc()))
