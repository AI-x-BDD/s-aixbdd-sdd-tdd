"""Goal 2C 合成測試共用函式。"""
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
