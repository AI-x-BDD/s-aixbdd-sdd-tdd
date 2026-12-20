"""第09輪。所有證據獨佔建立；只將公開工具事件交給狀態機。"""
from pathlib import Path as P
import json, hashlib, datetime, re, time, os, subprocess, tempfile, secrets, sys
Q=P(__file__).resolve().parent
B=Q.parent
D=B/'transition-scope'
ROOT=Q.parents[6]
def require(test,why):
    if not test: raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def hashfile(f):
    require(f.is_file() and not f.is_symlink(), '非實體檔案 '+f.name)
    return sha(f.read_bytes())
def read(f):return json.loads(f.read_text())
def put(f,b):
    f.parent.mkdir(parents=True,exist_ok=True)
    with f.open('xb') as out:
        out.write(b);out.flush();os.fsync(out.fileno())
def encode(v):return json.dumps(v,ensure_ascii=False,indent=1).encode()
def save(f,v):put(f,encode(v))
def stamp(r):return {str(f.relative_to(r)):hashfile(f) for f in sorted(r.rglob('*')) if f.is_file()}
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def check(root,files):
    for name,h in files.items():
        require(not P(name).is_absolute() and not {'.spec-kit','..'}.intersection(P(name).parts),'不允許路徑')
        require(hashfile(root/name)==h,'雜湊不符 '+name)
    return len(files)
def inputs():
    expected=read(B/'rewrite-trace/preflight.json')['project']
    require(len(expected)==21,'21 檔')
    project={'project/'+k:(ROOT if k.startswith('.agents/') else B/'late-release/common/project')/k for k in expected}
    project['draft.md']=B/'late-release/samples/03/draft.md'
    vals={k:hashfile(f) for k,f in project.items()}
    require(vals=={'project/'+k:h for k,h in expected.items()}|{'draft.md':read(B/'late-release/samples/03/paths.json')['draft.md'][0][1]},'輸入')
    for m in read(D/'initial.json').values():
        require(vals=={k:v for k,v in m.items() if k!='start.md'},'歷史基線')
    return project
def history():
    counts={'v4':check(ROOT,read(B/'v4-results/v4.json'))}
    for s in ('late-release','rewrite-trace','rewrite-preservation','decision-scope','transition-scope'):
        counts[s]=check(B/s,read(B/s/'manifest.json')['files'])
    counts['freeze']=check(D,read(D/'freeze.json')['files'])
    samples=stamp(D/'samples'); locks=[]
    for s in 'RFDTK':
        l=read(D/(s+'-lock.json'));f=D/(s+'.json')
        require(l['hash']==hashfile(f) and l['scores']==read(f) and l['samples']==samples,'舊鎖')
        locks.append(l['utc'])
    require(sorted(set(locks))==locks==read(D/'verified.json')['locks'],'先後')
    counts.update(samples=len(samples),locks=len(locks),input=len(inputs()))
    return counts
def paired(events):
    opened={};done=set()
    for i,(t,event,d) in enumerate(events):
        if i:require(events[i-1][0]<=t,'時間倒置')
        if d['type']=='agent_message':
            require(event=='item.completed','公開訊息不完整')
            continue
        require(d['type']=='command_execution' and d.get('id') and d.get('command'),'不支援的事件')
        k=d['id']
        if event=='item.started':
            require(k not in opened and k not in done,'重複開始')
            opened[k]=i
        else:
            require(event=='item.completed' and k in opened and 'exit_code' in d,'缺開始或結束')
            a=opened.pop(k)
            require(events[a][2]['command']==d['command'] and events[a][0]<t,'命令或時序矛盾')
            done.add(k)
            yield k,a,i
    require(not opened,'缺完成')
def window(start,end,left,right):
    require(start<end and left<right,'界線不明')
    if start<=left<=end or start<=right<=end:return '跨界'
    if end<left:return '前段'
    if start>right:return '後段'
    return '窗內'
