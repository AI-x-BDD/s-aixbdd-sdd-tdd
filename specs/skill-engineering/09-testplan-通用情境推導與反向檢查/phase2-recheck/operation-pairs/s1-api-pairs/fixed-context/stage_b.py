from importlib import import_module
from lab import *
from concurrent.futures import ThreadPoolExecutor
m=import_module('continue')
def check(n):
 o=q/'samples'/('%03d'%n)
 a=load(o/'result.json')
 assert a['code']==0 and a['intact']
 assert all(sha((o/(k+'.md')).read_bytes())==h for _,k,h in a['events'])
def safe(n):
 check(n)
 f=q/'samples'/('%03d'%n)/'T1.md'
 assert f.is_file()
 return not re.search(r'/var/|/Users/|評分鍵|盲測|揭組|fixed-context|fixed-transfer|h2c-review|試驗組|對照組|實驗組|\bE[012]\b|N[1-5] E|\b[AB][0-3] 組',f.read_text())
m.verify()
for i in range(1,61): check(i)
if sys.argv[1]=='first':
 jobs=list(range(61,106,3))
elif sys.argv[1]=='next':
 jobs=[]
 for i in range(61,106,3):
  assert safe(i)
  jobs.extend([i+1,i+2])
else:raise ValueError
assert all(not (q/'samples'/('%03d'%i)).exists() for i in jobs)
def go(i):
 m.runone(i)
 if not m.halt.is_set() and (i-61)%3==0 and not safe(i):
  m.halt.set()
  raise ValueError('需核對 T1')
with ThreadPoolExecutor(max_workers=15) as pool:list(pool.map(go,jobs))
