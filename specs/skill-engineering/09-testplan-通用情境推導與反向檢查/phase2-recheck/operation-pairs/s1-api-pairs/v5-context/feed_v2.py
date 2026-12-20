import batch
from lab import *
def transform(b,k):
 if k not in ['A2','A3']:return b
 s=b.decode()
 t=re.sub(r'；(?= *C[0-9]+\s)','；\n',s)
 assert t.replace('；\n','；')==s and t!=s,'round trip'
 ids=[]
 for row in t.splitlines():
  if not row.strip():continue
  assert row.count('｜')==1 and row.split('｜')[0].count('→')==1,'format'
  ids.append(int(re.search(r'C(\d+)\s',row)[1]))
 assert ids==list(range(1,len(ids)+1)),'ids'
 if k=='A3':
  v,n=re.subn(r'(?m)^([^｜\n]*?→)([^｜\n]+)｜',lambda m:m[1]+'□'*len(m[2])+'｜',t)
  assert len(v)==len(t) and n==len(ids);return v.encode()
 return t.encode()
batch.transform=transform
if __name__=='__main__':
 batch.key=load('onekey.json');batch.roots=load('oneroots.json')
 ns=sorted(n for n,(a,s) in batch.key.items() if a[1] in sys.argv[1])
 with batch.cf.ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(batch.job,ns))
