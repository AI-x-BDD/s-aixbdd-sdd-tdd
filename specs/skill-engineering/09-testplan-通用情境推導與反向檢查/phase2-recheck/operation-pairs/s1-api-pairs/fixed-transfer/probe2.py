from diag import *
r=P(tempfile.mkdtemp());out=q/'probe2';out.mkdir();w=Diagnostic(r,out)
for i,k in enumerate(seq,3):
 f=r/(k+'.md');tmp=r/'draft';tmp.write_text('partial');w.scan()
 assert not (r/f'next{i}.md').exists() and not (out/f.name).exists()
 tmp.write_text(k);tmp.rename(f);w.scan()
 assert (r/f'next{i}.md').exists()==(i<5)
 f.write_text('overwrite');w.scan()
 assert (out/f.name).read_text()==k
w.close();assert len(w.events)==6 and len(w.releases)==2
dump('probe2/pass.json',[now(),seq])
