from prompts import *
from relation import extract
stage=sys.argv[1]
z=load('freeze.json')
assert all(sha((q/k).read_bytes())==d for k,d in z['files'].items())
ss=q/'samples';ini=load('initial.json');ns=sorted(ini)
def lock(name,file):
 values=load(file)
 assert sorted(values)==ns
 dump(name,dict(utc=now(),scores=values,hash=sha((q/file).read_bytes()),samples=stamp(ss)))
def verify(name,file):
 t=load(name);assert t['samples']==stamp(ss) and t['hash']==sha((q/file).read_bytes())
if stage=='blind':
 for n in ns:
  r=P(load('roots.json')[n]);o=ss/n
  for f in ['draft','review','final']:
   path=(r if f=='draft' else o)/(f+'.md')
   if not path.exists():continue
   txt=path.read_text()
   dump('anonymous/'+n+'/'+f+'.json',extract(txt)) if False else put(q/'anonymous'/n/(f+'.json'),json.dumps(extract(txt),ensure_ascii=False).encode())
   put(q/'anonymous'/n/(f+'.md'),path.read_bytes())
elif stage=='lock':lock('blind-lock.json','products.json')
else:
 verify('blind-lock.json','products.json')
 if stage=='trace':
  for n in ns:
   put(q/'traces'/n/'decision.md',(P(load('roots.json')[n])/'decision.md').read_bytes())
   put(q/'traces'/n/'ops.json',(ss/n/'operations.json').read_text().replace(extra,'').encode())
 elif stage=='seal':lock('scores-lock.json','history.json')
 elif stage=='reveal':
  verify('scores-lock.json','history.json')
  print(load('key.json'))
