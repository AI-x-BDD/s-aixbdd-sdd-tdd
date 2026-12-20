from run import *
def transform(b,k):
 if k not in ['A2','A3']:return b
 s=b.decode();lines=s.splitlines();assert all(t.count('→')==t.count('｜')==1 for l in lines if l.strip() for t in l.split('；') if t.strip()),'format'
 t=s.replace('；','；\n');assert t.replace('；\n','；')==s,'ambiguous'
 if k=='A3':t=re.sub('→([^｜\n]+)｜',lambda m:'→'+'□'*len(m[1])+'｜',t)
 return t.encode()
def job(n):
 arm,src=key[n];r=P(roots[n])
 if src:
  f='selected' if arm=='A5' else 'candidates'
  s=q/'samples'/src
  if not (s/(f+'.md')).is_file():
   dump('missing/'+n+'.json',dict(src=src,reason='absent'));return
  b=(s/(f+'.md')).read_bytes()
  assert b and b==(P(roots[src])/(f+'.md')).read_bytes()
  try:u=transform(b,arm)
  except AssertionError as e:
   dump('missing/'+n+'.json',dict(src=src,reason=str(e)));return
  put(r/(f+'.md'),u);dump('feeds/'+n+'.json',dict(utc=now(),src=src,file=f,original=sha(b),fed=sha(u),lines=u.count(b'\n')))
 if run(n):raise RuntimeError(n)
if __name__=='__main__':
 key=load('onekey.json');roots=load('oneroots.json')
 (q/'feeds').mkdir(exist_ok=True);(q/'missing').mkdir(exist_ok=True)
 group=sys.argv[1];ns=sorted(n for n,(a,s) in key.items() if a[1] in group)
 with cf.ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(job,ns))
