"""離線核對八工具的真實宣告、分頁和渲染。禁止啟動服務。"""
import sys, json, hashlib
from pathlib import Path

def deny(event,args):
    if event in ('subprocess.Popen','os.system','os.posix_spawn','socket.connect','socket.getaddrinfo'):
        raise RuntimeError('offline only')
sys.addaudithook(deny)
root=Path(__file__).resolve().parent
lib=root.parent/'artifact-diagnosis-batch-2m'
def pin(p,h):
    if p.is_symlink() or hashlib.sha256(p.read_bytes()).hexdigest()!=h:
        raise ValueError(p.name)
pin(lib/'manifest.json','d71f3bc01fd7d5be85e24d66e83d23a057334b3eec372209698403e44bdc31c5')
pin(lib/'freeze.json','d9318f79fcb6c4f7a90e993e3898d89cab73a007e3ae7144570104815e6f2943')
freeze=json.loads((lib/'freeze.json').read_bytes())
for name,h in freeze['files'].items():
    if name.endswith('.py'):pin(lib/name,h)
sys.path.insert(0,str(lib))
from observation import identity,ACT,run_actor,layout,render,sha,pages,perform,NAMES,MODEL,Client
if identity()!=freeze['identity'] or run_actor.__globals__['perform'] is not perform or perform.__globals__['Client'] is not Client:
    raise ValueError('path')
docs=json.load(sys.stdin)
layout(docs)
instructions=json.loads((root/'instructions.json').read_bytes())
if len(instructions)!=3 or any(s in ''.join(instructions) for s in ['replace_once','replace_batch','T1','T2','T3']):raise ValueError('prompt')
hashes=[]
for n,task in enumerate(instructions):
    available=dict(docs,current='離線替身',**{key:'離線替身' for key in NAMES[:n]})
    rendered=render(task,n,'00000000','aaaaaaaa',available)
    hashes.append(sha(rendered.encode()))
print(json.dumps(dict(model=MODEL,tools=[tool['name'] for tool in ACT],identity=identity(),
    pages={k:[sha(s.encode()) for s in pages(v)] for k,v in docs.items()},
    renderSamples=hashes,controllerFreeze=hashlib.sha256((lib/'freeze.json').read_bytes()).hexdigest())))
