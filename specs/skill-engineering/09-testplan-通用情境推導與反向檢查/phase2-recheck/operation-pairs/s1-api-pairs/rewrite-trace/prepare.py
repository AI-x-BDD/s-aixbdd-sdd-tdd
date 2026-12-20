from watch import *
from relation import extract
old=p/'late-release'
def check(root,d):
 assert all(sha((root/k).read_bytes())==h for k,h in d.items())
check(P('.'),load(v/'v4.json'));check(old,load(old/'manifest.json')['files'])
assert args==load(old/'freeze.json')['args']
basefiles={k:(old/'common/project'/k).read_bytes() for k in stamp(old/'common/project')}
for k in basefiles:
 if k.startswith('.agents/'):basefiles[k]=P(k).read_bytes()
assert len(basefiles)==21
assert {k:sha(b) for k,b in basefiles.items() if k.startswith('.agents/')}=={k:sha(b) for k,b in base('extra').items() if k.startswith('.agents/')}
samples={};roots0=load(old/'roots.json')
for f in sorted((old/'samples').glob('*/draft.md')):
 n=f.parent.name;s=f.read_text()
 if '風險' not in s or not all(t in s for t in ['US1','US2','US3']):continue
 if not any(all(x['fields'].get(k,[0,''])[1] for k in ['前置條件','輸入','觀測通道','預期輸出','必須不變','預期 Red']) for x in extract(s)):continue
 assert load(f.parent/'paths.json')['draft.md'][0][1]==sha(f.read_bytes())
 samples[n]=f
sources=['11']+[n for n in sorted(samples) if n!='11'][:4]
assert set(sources)==set(['01','03','06','08','11'])
assert len({roots0[n] for n in sources})==len({sha(samples[n].read_bytes()) for n in sources})==5
refs={'01':885,'03':977,'06':946,'08':637,'11':815}
for n in sources:
 v1=next(x for x in extract(samples[n].read_text()) if x['line']==refs[n])
 assert all(v1['fields'][k][1] for k in ['前置條件','輸入','觀測通道','預期輸出','必須不變','預期 Red'])
def preflight():
 tests=[]
 for g in range(3):
  with tempfile.TemporaryDirectory() as tmp:
   r=P(tmp)/'unit';o=P(tmp)/'external';o.mkdir()
   put(r/'draft.md',b'BODY\n');put(r/'start.md',starts[g].encode())
   dec='保留已確認內容；未定\n錯誤決定  \n'.encode()
   if g==2:
    put(o/'src',dec);transfer(o/'src',r,sha(dec))
   w=Watch(r,o,stamp(r));w.scan();assert not w.sent
   if g==1:
    put(r/'d.tmp',dec);(r/'d.tmp').rename(r/'decision.md');w.scan()
    assert (o/'decision.md').read_bytes()==dec and (r/'next6.md').read_text()==later['decision']
   assert not (r/'next7.md').exists()
   cmd="printf 'first' > body.tmp && mv body.tmp review.md"
   z=subprocess.run(['/bin/sh','-c',cmd],cwd=r)
   w.tool({'type':'item.completed','item':dict(id='item',type='command_execution',command=cmd,status='completed',exit_code=z.returncode)})
   w.scan();assert (r/'next7.md').read_text()==later['review']
   (r/'review.md').write_text('changed');w.scan();put(r/'final.md',b'final')
   w.tool({'type':'item.completed','item':dict(type='file_change',changes=[dict(path='final.md',kind='add')],status='completed')})
   w.close()
   assert (o/'review.md').read_text()=='first' and len(w.tools)==2 and w.tools[0][-1]['command']==cmd and w.tools[0][-1]['exit_code']==0
   assert len(w.events)==3+(g==1) and w.seq==(['decision.md'] if g==1 else [])+['review.md','final.md']
   tests.append(g)
 for kind in ['gate','tamper','empty','mismatch']:
  with tempfile.TemporaryDirectory() as tmp:
   r=P(tmp)/'unit';o=P(tmp)/'external';o.mkdir();put(r/'draft.md',b'body');w=Watch(r,o,stamp(r))
   if kind=='gate':
    put(r/'gate.md',b'pending');w.close();assert not w.sent
   elif kind=='empty':
    put(r/'decision.md',b'');w.scan();assert not w.sent
   else:
    try:
     if kind=='tamper':(r/'draft.md').write_text('changed');w.verify()
     else:transfer(r/'draft.md',r,sha(b'bad'))
    except AssertionError:pass
    else:raise AssertionError(kind)
   tests.append(kind)
 return tests
if __name__=='__main__':
 print(sources,preflight())
