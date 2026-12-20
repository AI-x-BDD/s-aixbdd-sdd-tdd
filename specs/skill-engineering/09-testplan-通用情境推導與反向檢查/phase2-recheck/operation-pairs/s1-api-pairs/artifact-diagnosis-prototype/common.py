"""Goal 2A 合成測試共用函式。"""
from pathlib import Path as P
import hashlib, json, time, datetime as dt, os, tempfile, subprocess, threading, sys, queue, secrets, signal
Q=P(__file__).resolve().parent
B=Q.parent
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def check(ok,why):
    if not ok:raise ValueError(why)
def enc(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,indent=1).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def get(p):return json.loads(p.read_bytes())
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:
        f.write(b);f.flush();os.fsync(f.fileno())
    p.chmod(0o400)
def save(p,v):put(p,enc(v))
def digest(p):
    check(not p.is_symlink() and p.is_file(),'invalid_file')
    return sha(p.read_bytes())
def stamp(root):return {str(p.relative_to(root)):digest(p) for p in sorted(root.rglob('*')) if p.is_file()}
def record(p,v):
    with p.open('ab') as f:
        f.write(json.dumps(dict(utc=utc(),mono=time.monotonic_ns(),**v),ensure_ascii=False).encode()+b'\n')
        f.flush();os.fsync(f.fileno())
def setup_hashes():
    counts={};head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=Q,text=True).strip()
    check(head=='98bc1cc87565007b7586e1e344a9a735e592b156','HEAD')
    for name in ['transition-scope','attribution-preservation','attribution-preservation-v2','attribution-preservation-controller-v3']:
        r=B/name;counts[name]={}
        for f in ('freeze.json','manifest.json'):
            p=r/f
            if not p.exists():continue
            data=get(p);m=data.get('files',data)
            for k,h in m.items():
                check(not P(k).is_absolute() and not {'..','.spec-kit'}.intersection(P(k).parts) and digest(r/k)==h,'history')
            counts[name][f]=[len(m),digest(p)]
    return dict(head=head,history=counts,version=subprocess.check_output(['codex','--version'],text=True).strip())
if __name__=='__main__':
    save(Q/'baseline.json',dict(start='2026-12-18T13:06:25+00:00',**setup_hashes()))
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['codex','app-server','generate-json-schema','--experimental','--out',tmp],check=True)
        save(Q/'schema.json',{p.stem:get(p) for p in P(tmp).rglob('*.json') if p.stem in ['DynamicToolCallParams','DynamicToolCallResponse','ThreadStartParams','ThreadStartResponse','TurnStartParams','ThreadTokenUsageUpdatedNotification']})
