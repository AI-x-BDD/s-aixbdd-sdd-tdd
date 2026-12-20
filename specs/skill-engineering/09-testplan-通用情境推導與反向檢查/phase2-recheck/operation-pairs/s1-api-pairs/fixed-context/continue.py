from lab import *
import concurrent.futures as cf, threading
halt=threading.Event()
def verify():
 z=load('freeze.json')
 assert all(sha((q/k).read_bytes())==h for k,h in z['files'].items())
 assert subprocess.check_output(['codex','--version'],text=True).strip()==z['cli']
 o=q/'samples/001';l=load(o/'lock.json')
 assert l['pass'] is False and all(sha((o/k).read_bytes())==h for k,h in l['hash'].items())
def child():
 verify()
 n=int(sys.argv[1])
 assert 2<=n<=105
 src=(q/'run.py').read_text()
 stop="for j in range(1,n):assert load('samples/%03d/lock.json'%j)['pass'] is True"
 assert src.count(stop)==1
 exec(compile(src.replace(stop,'pass'),'run.py','exec'),globals())
def runone(n):
 if halt.is_set():return
 try:
  subprocess.run([sys.executable,'-B',str(q/'continue.py'),str(n)],check=True,stdout=subprocess.DEVNULL)
  o=q/'samples'/('%03d'%n)
  z=load(o/'result.json')
  assert z['intact'] and z['code']==0
  seq=(['T1'] if n>=61 and (n-61)%3==0 else [])+['T2','T3','T4']
  seen=[t for _,t,h in z['events']]
  assert seen==seq or (seen and seen[-1]=='gate' and seen[:-1]==seq[:len(seen)-1] and ('T1' not in seq or 'T1' in seen))
  assert all(sha((o/(t+'.md')).read_bytes())==h for _,t,h in z['events'])
  verify()
  print(now(),n,'ok',flush=True)
 except Exception:
  halt.set()
  print(now(),n,'STOP',flush=True)
  raise
if __name__=='__main__':
 if sys.argv[1].isdigit():child()
 else:
  verify()
  assert sys.argv[1]=='A'
  with cf.ThreadPoolExecutor(max_workers=10) as pool:list(pool.map(runone,range(12,61)))
