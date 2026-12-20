from lab import *
def split(f):
 a=f.read_text()
 heads=list(re.finditer(r'^#{3,6} +(?:\*\*)?([A-Z]{1,6}[-_]\d+)\b.*',a,re.M))
 for i,m in enumerate(heads):
  text=a[m.start():heads[i+1].start() if i+1<len(heads) else len(a)]
  yield (m[1],a.count('\n',0,m.start())+1,re.split(r'\n#{1,3} ',text)[0])
def cases(n,k):return list(split(q/'samples'/n/(k+'.md')))
def summary():
 for f in sorted(q.glob('samples/*/plan.md')):
  n=f.parent.name;r=json.loads((f.parent/'result.json').read_text())
  s=' '.join(k[:2]+str(len(cases(n,k))) for k in ['draft','review','checked','plan'] if k in r)
  print(n,s,len(json.loads(r['firstCheck']['stdout'])['findings']),len(json.loads(r['finalCheck']['stdout'])['findings']))
def grep(ns,k,pattern):
 for n in ns.split(','):
  print(n,' '.join(id+' '+body.splitlines()[0].split(id)[-1].strip()[:22] for id,line,body in cases(n,k) if re.search(pattern,body,re.I)))
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
