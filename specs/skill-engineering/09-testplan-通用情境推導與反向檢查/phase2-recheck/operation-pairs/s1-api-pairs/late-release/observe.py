from lab import *
import os
checkpath='.agents/skills/testplan/scripts/check_testplan.py'
hook="""    # 隔離診斷專用，先保存受查位元組，不改查核條件。
    import time
    root = Path(__file__).resolve().parents[5]
    f = args.testplan.resolve()
    if f.is_file() and root in f.parents:
        archive = root / '.observed'
        archive.mkdir(exist_ok=True)
        key = str(time.time_ns())
        (archive / (key + '.path')).write_text(str(f.relative_to(root)))
        (archive / (key + '.tmp')).write_bytes(f.read_bytes())
        (archive / (key + '.tmp')).rename(archive / (key + '.md'))
"""
def instrument(b):
 mark=b'    spec = read(args.spec)'
 assert b.count(mark)==1
 return b.replace(mark,hook.encode()+mark)
def complete(b):
 m=re.search(r'^## [^\n]*風險[^\n]*未涵蓋[^\n]*\n([^#]*(?:#[^#][^#]*)*)',b.decode(errors='replace'),re.M)
 if not m:return False
 body=re.sub(r'<!--.*?-->|\{\{.*?\}\}|\[待.*?\]|TODO|TBD|待填寫|待補','',m[1],flags=re.S|re.I)
 return bool(re.search(r'[一-鿿a-zA-Z0-9]{3}',body))
proper='project/'+dest
stages=['gate.md','candidates.md','draft.md','review.md','reverse.md','checked.md','derived.md','findings.md','revised.md']
class Watch:
 def __init__(self,r,out):
  self.r=r;self.out=out;self.seen={};self.events=[];self.all=set()
 def scan(self):
  r=self.r
  paths=set(stages+[proper,'testplan.md'])
  for path,dirs,files in os.walk(r):
   dirs[:]=[d for d in dirs if d not in ('.uv-cache','.git','templates','__pycache__')]
   if 'testplan.md' in files:paths.add(str((P(path)/'testplan.md').relative_to(r)))
  paths.update(str(f.relative_to(r)) for f in (r/'.observed').glob('*.md'))
  for k in sorted(paths):
   f=r/k
   try:
    if f.is_symlink() or r.resolve() not in f.resolve().parents:continue
    st=f.stat();sig=(st.st_mtime_ns,st.st_size,st.st_ino)
    if self.seen.get(k)==sig:continue
    b=f.read_bytes()
   except (FileNotFoundError,IsADirectoryError):continue
   self.seen[k]=sig;h=sha(b);file=self.out/'observed'/h
   if not file.exists():put(file,b)
   typ='check' if k.startswith('.observed/') else 'file'
   where=f.with_suffix('.path').read_text() if typ=='check' else k
   event=[now(),typ,where,h,len(b),int(complete(b)),st.st_mtime_ns,k]
   self.events.append(event)
   with (self.out/'events.tsv').open('a') as g:print(*event,sep='\t',file=g)
 def close(self):
  self.scan();idx={}
  for e in self.events:
   _,typ,k,h,size,ok,ts,_=e
   if not size:continue
   if typ=='check':ts=int(P(e[-1]).stem)
   idx.setdefault(k,[]).append((ts,h,ok,typ))
  for k,v in idx.items():
   v.sort()
   def save(name,h):put(self.out/name,(self.out/'observed'/h).read_bytes())
   if k in stages:save(k,v[0][1]);continue
   label='' if k==proper else 'outside/'+sha(k.encode())[:10]+'/'
   a=next((h for _,h,ok,t in v if ok),None)
   if a:save(label+'plan.md',a)
   c=next((h for _,h,ok,t in v if t=='check'),None)
   if c:save(label+'precheck.md',c)
   f=self.r/k
   if f.is_file():put(self.out/(label+'delivery.md'),f.read_bytes())
  put(self.out/'paths.json',json.dumps(idx,ensure_ascii=False,indent=1).encode())
