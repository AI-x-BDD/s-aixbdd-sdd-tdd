from batch import *
def test():
    d=real_docs();out={}
    for s in ORDER:
        with tempfile.TemporaryDirectory() as t:
            v=P(t)
            for f in NAMES:put(v/f,title().encode())
            m=package(d,s,v,False,[])
            check(set(m)&set(NAMES)=={NAMES[i] for i in FILES[s]},'projection')
            out[s]=list(m)
            for width in [1,2]:
                z=batches(m,width)
                check(all(''.join(x for g in z for k,i,x in g if k==f)==m[f] for f in m),'join')
            for f in NAMES:(v/f).unlink()
            for b in [False,True]:
                z=package(d,s,v,b,[]);check(set(z)&set(NAMES)==set(),'missing')
                opportunity(z,s,dict(codes=z['status.md'][0]*len(FIELDS[s].split())))
    out['pages']={k:len(pages(x)) for k,x in d.items()}
    out['resume']=recover(Q/'synth01/actor')
    return out
if __name__=='__main__':save(Q/'projection.json',test())
