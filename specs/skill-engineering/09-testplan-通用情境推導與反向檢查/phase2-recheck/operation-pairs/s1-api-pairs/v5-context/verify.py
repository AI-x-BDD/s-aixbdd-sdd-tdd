from feed_v2 import *
def verify():
 h=stamp(p.parents[2]);assert h==load('history.json')
 v4=load('../v4-results/v4.json')
 assert all(sha(P(k).read_bytes())==v for k,v in v4.items())
 for a in ['freeze','second-lock']:
  for k,v in load(a+'.json')['hashes'].items():
   data=(q/k).read_bytes()
   if k=='check.py':
    suffix=(q/'check-delta.md').read_text().split('```python')[1].lstrip().split('```')[0].encode()
    assert data.endswith(suffix) and sha(data[:-len(suffix)])==v
   else:assert sha(data)==v
 adapter=load('adapter-lock.json')
 assert adapter['adapter']==sha((q/'feed_v2.py').read_bytes()) and adapter['notes']==sha((q/'adapter.md').read_bytes())
 det={};extra={};num=0
 for tag in ['one','two']:
  lock=load(tag+'-lock.json')
  assert sha((q/(tag+'.tsv')).read_bytes())==lock['scores']
  for n,d in load(tag+'roots.json').items():
   r=P(d);s=q/'samples'/n
   assert stamp(s)==lock['samples'][n]
   old=load(tag+'initial.json')[n];num+=len(old)
   assert all(sha((r/k).read_bytes())==v for k,v in old.items())
   changes=[k for k in stamp(r/'project') if 'project/'+k not in old]
   if changes:extra[n]=changes
   record=load(s/'run.json')
   v=det[n]=dict(code=record['code'],kinds=sorted(set(record['kinds'])),artifacts={})
   if tag=='one':
    k,src=load('onekey.json')[n]
    if src:
     a=load('feeds/'+n+'.json');f=a['file']+'.md';b=(q/'samples'/src/f).read_bytes();u=transform(b,k)
     assert a['src']==src and sha(b)==a['original'] and sha(u)==a['fed'] and u==(s/f).read_bytes()==(r/f).read_bytes()
     if k!='A5':assert sha(u)==adapter['inputs'][src][{'A1':0,'A2':1,'A3':2,'A4':0}[k]]
     v['feed']=a
   for l in (s/'events.tsv').read_text().splitlines():
    t,k,hsh,size=l.split();b=(s/k/(hsh+'.md')).read_bytes();assert len(b)==int(size) and sha(b)==hsh
    v['artifacts'].setdefault(k,[]).append(hsh)
   for k,vs in v['artifacts'].items():
    f=r/'project'/dest if k=='plan' else r/(k+'.md')
    assert sha(f.read_bytes())==vs[-1]
    if k=='plan':assert (s/'delivery.md').read_bytes()==f.read_bytes()
 print('history',len(h),'v4',len(v4),'seeds',num,'samples',len(det),'extra',extra)
 dump('integrity.json',dict(utc=now(),history=len(h),v4=len(v4),initial=num,extra=extra,details=det))
if __name__=='__main__':verify()
