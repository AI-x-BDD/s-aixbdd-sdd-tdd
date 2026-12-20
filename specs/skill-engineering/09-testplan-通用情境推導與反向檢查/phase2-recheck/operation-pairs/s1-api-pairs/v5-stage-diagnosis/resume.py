from lab import *
def validate():
 data=load('pause-07/checkpoint.json')
 assert all(sha((q/k).read_bytes())==h for k,h in load('freeze.json')['hashes'].items())
 assert sha((q/'events.tsv').read_bytes())==data['events']
 assert sha((q/'pause-07/restore.zip').read_bytes())==data['restore']
 assert stamp(p.parents[2])==load('history.json')
 assert all(sha(P(f).read_bytes())==h for f,h in json.loads((v/'v4.json').read_text()).items())
 roots=load('roots.json')
 with zipfile.ZipFile(q/'pause-07/restore.zip') as z:
  for k in z.namelist():
   n,f=k.split('/',1);a=P(roots[n])/f
   assert z.read(k)==a.read_bytes(),k
 for n,r in roots.items():
  if int(n)>7:assert stamp(P(r))==load('initial.json')[n]
 for row in (q/'events.tsv').read_text().splitlines():
  t,n,k,h,size,ns=row.split()
  assert sha((q/'observed'/n/k/(h+'.md')).read_bytes())==h
 print('35 environments verified',flush=True)
def more():
 roots=load('roots.json');seen={}
 while not (q/'resume.done').exists():
  for n,r in roots.items():
   if int(n)<8:continue
   for k in stage:
    f=P(r)/'project'/dest if k=='plan' else P(r)/(k+'.md')
    try:
     st=f.stat();sig=(st.st_mtime_ns,st.st_size,st.st_ino)
     if seen.get((n,k))==sig:continue
     b=f.read_bytes()
    except FileNotFoundError:continue
    seen[n,k]=sig;h=sha(b);out=q/'observed'/n/k/(h+'.md')
    if not out.exists():put(out,b)
    with (q/'resume.tsv').open('a') as g:print(now(),n,k,h,len(b),st.st_mtime_ns,sep='\t',file=g)
  time.sleep(.18)
def events():
 return (q/'events.tsv').read_text()+(q/'resume.tsv').read_text()
def dispatch():
 roots=load('roots.json');initial=load('initial.json');locks={};na=[]
 pairs=load('key.json')
 for n,(arm,src) in sorted(pairs.items()):
  if not src:continue
  assert stamp(P(roots[n]))==initial[n]
  hs=[x.split()[3] for x in events().splitlines() if x.split()[1:3]==[src,'draft'] and int(x.split()[4])]
  if not hs:
   assert (P(roots[src])/'gate.md').exists() and not (P(roots[src])/'project'/dest).exists()
   na.append(n);continue
  h=hs[0];b=(q/'observed'/src/'draft'/(h+'.md')).read_bytes()
  assert sha(b)==h and b.strip() and b==(P(roots[src])/'draft.md').read_bytes()
  locks[n]=h
 for j in range(16,36,2):
  a,b=str(j),str(j+1)
  assert locks.get(a)==locks.get(b)
  assert [k for k in initial[a] if initial[a][k]!=initial[b][k]]==['project/'+target]
 for n,h in locks.items():
  src=pairs[n][1];put(P(roots[n])/'draft.md',(q/'observed'/src/'draft'/(h+'.md')).read_bytes())
  assert sha((P(roots[n])/'draft.md').read_bytes())==h
 dump('feed.json',dict(utc=now(),hashes=locks,na=na))
 print('NA',na,'ready',list(locks))
if __name__=='__main__':
 if sys.argv[1]=='resume':
  validate()
  dump('resumed.json',dict(utc=now(),prior=sha((q/'pause-07/checkpoint.json').read_bytes()),rule='保留35格，缺合法初稿的兩個接續位置不可執行。不補抽、不代寫、不降低門檻。維持本批凍結輸入。',script=sha(P(__file__).read_bytes())))
  more()
 else:dispatch()
