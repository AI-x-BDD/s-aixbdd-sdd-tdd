"""僅使用一次性工作區與模型目錄，不讀正式樣本內容。"""
import json, hashlib, time, os, sys, tempfile, subprocess, secrets, threading, datetime, signal
from pathlib import Path as P
ROOT=P(__file__).resolve().parent
BASE=ROOT.parent
MODEL='gpt-6.2-sol'
def expect(ok,why):
    if not ok:raise ValueError(why)
def digest(data):return hashlib.sha256(data).hexdigest()
def read(p):return json.loads(p.read_text())
def put(p,data):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as out:out.write(data)
def save(p,data):put(p,json.dumps(data,ensure_ascii=False,indent=2).encode())
def stamp(p):
    d={}
    for f in sorted(p.rglob('*')):
        expect(not f.is_symlink(),'symlink')
        if f.is_file():d[str(f.relative_to(p))]=digest(f.read_bytes())
    return d
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def cli(base,r,mode='direct',write=True):
    ver=subprocess.check_output(['codex','--version'],text=True).strip()
    expect(ver=='codex-cli 0.178.0','version')
    m=next(x for x in read(P.home()/'.codex/models_cache.json')['models'] if x['slug']==MODEL)
    expect(m['tool_mode']=='code_mode_only' and m['shell_type']=='unified_exec','source_model')
    old=digest(json.dumps(m,sort_keys=True).encode())
    expect(mode in ('direct','code_mode_only'),'mode')
    m['tool_mode']=mode
    path=base/'catalog.json'
    save(path,{'models':[m]})
    rights='write' if write else 'read'
    profile='permissions={sealed={filesystem={":minimal"="read",":workspace_roots"="'+rights+'","/opt/homebrew"="read"},network={enabled=false}}}'
    args=['codex','exec','--ephemeral','--skip-git-repo-check','--json','--ignore-user-config','-m',MODEL]
    for v in ['model_reasoning_effort="medium"','approval_policy="never"','project_doc_max_bytes=0',profile,'default_permissions="sealed"','web_search="disabled"','model_catalog_json='+json.dumps(str(path))]:
        args+=['-c',v]
    for f in ['memories','shell_snapshot','multi_agent','enable_mcp_apps']:args+=['--disable',f]
    env=dict(os.environ,PATH='/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(r),ZDOTDIR=str(r))
    settings=dict(ver=ver,model=MODEL,effort='medium',mode=mode,source=old,catalog=digest(path.read_bytes()),shell=m['shell_type'],profile=profile,web_search='disabled',args=[v if not v.startswith('model_catalog_json=') else 'model_catalog_json=<temporary>' for v in args])
    return args,env,settings
