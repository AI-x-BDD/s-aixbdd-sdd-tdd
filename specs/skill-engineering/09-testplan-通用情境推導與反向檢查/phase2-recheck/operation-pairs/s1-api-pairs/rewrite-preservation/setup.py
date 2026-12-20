from watch import *
from relation import extract
h=p/'rewrite-trace';l=p/'late-release'
root=P(subprocess.check_output(['git','rev-parse','--show-toplevel'],text=True).strip())
z=load(h/'freeze.json')
assert z['args']==args and z['msg']==msg and z['cli']==subprocess.check_output(['codex','--version'],text=True).strip()
assert starts[1].count(extra)==1 and starts[1].replace(extra,'')==starts[0]
assert not (q/'freeze.json').exists()
for k,d in load(v/'v4.json').items():assert sha((root/k).read_bytes())==d,k
project={k:((root if k.startswith('.agents/') else l/'common/project')/k).read_bytes() for k in load(h/'preflight.json')['project']}
assert len(project)==21
with tempfile.TemporaryDirectory() as tmp:
 r=P(tmp);o=r/'output';o.mkdir();w=Watch(r,o,{})
 put(r/'review.md',b'ok');w.scan();assert (o/'review.md').read_bytes()==b'ok' and (r/'next7.md').read_text()==later['review']
 put(r/'final.md',b'end');w.close();assert w.seq==['review.md','final.md']
rng=secrets.SystemRandom();nums=rng.sample(range(1,11),10);keys={};roots={};ini={};prot={}
for s,d,m,lo,hi in rng.sample([('01','02','12',40,44),('03','08','01',52,60),('06','04','10',37,41),('08','15','11',31,34),('11','14','03',38,43)],5):
 a1=(l/'samples'/s/'draft.md').read_bytes();a2=(h/'samples'/d/'decision.md').read_bytes()
 ref=load(h/('handoff-'+m+'.json'))
 assert ref['source']==d and sha(a2)==load(h/'scores-lock.json')['data']['observed'][d+'/decision.md']
 rows=[x for x in extract(a1.decode()) if re.match(r'#### BE-\d+',x['title']) and lo<=int(x['title'][8:10])<=hi]
 assert len(rows)==hi-lo+1,(s,len(rows))
 prot[s]=rows
 pair=[]
 for g in rng.sample([0,1],2):
  n='%02d'%nums.pop();pair.append(n);keys[n]=[s,g];r=P(tempfile.mkdtemp(prefix='trial-'));roots[n]=str(r)
  for k,data in project.items():put(r/'project'/k,data)
  for k,data in [('draft.md',a1),('decision.md',a2),('start.md',starts[g].encode())]:put(r/k,data)
  ini[n]=stamp(r);assert ini[n]==dict(ref['initial'],**{'start.md':sha(starts[g].encode())})
 assert [k for k in ini[n] if ini[n][k]!=ini[pair[0]][k]]==['start.md']
for k,val in [('instructions',dict(starts=starts,later=later,msg=msg)),('key',keys),('roots',roots),('initial',ini),('protections',prot),('preflight',dict(pairs=5,positions=10,sole_difference=extra,release_test=True,v4=305,original_handoffs=5))]:dump(k+'.json',val)
dump('freeze.json',dict(utc=now(),args=args,msg=msg,cli=z['cli'],head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files=stamp(q)))
print('ready')
