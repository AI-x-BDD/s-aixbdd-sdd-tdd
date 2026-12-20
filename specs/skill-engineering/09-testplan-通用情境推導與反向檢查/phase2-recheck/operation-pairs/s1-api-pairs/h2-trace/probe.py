from observe import *
for i,seq in enumerate(sets):
 r=P(tempfile.mkdtemp());out=q/'probe'/str(i);out.mkdir(parents=True)
 if i:put(r/'after.md',b'original')
 w=Watch(r,out)
 for k in seq:
  assert not (out/(k+'.md')).exists()
  f=r/(k+'.md');tmp=r/'partial';tmp.write_bytes(b'draft');w.scan()
  if k=='first':assert not (r/'next.md').exists()
  tmp.write_bytes(k.encode());tmp.rename(f);w.scan()
  assert (out/f.name).read_text()==k
  if k=='first':assert (r/'next.md').read_bytes()==(q/'follow.md').read_bytes()
  f.write_text('overwrite');w.scan();assert (out/f.name).read_text()==k
 w.close();assert len(w.events)==2*len(seq)
dump('probe/pass.json',[now(),sets])
