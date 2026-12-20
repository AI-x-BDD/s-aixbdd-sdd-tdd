from judge import *
from collections import Counter
def joint(x):return '0' if '0' in x else '1' if set(x)=={'1'} else '?'
def scores(a):
    r,f,d,t,k=[a[s] for s in ORDER]
    e=joint(r);z=joint(f);m=d[-2:]
    m3='–' if '0' in m else '0' if m=='11' and t[1]=='0' else '?'
    m4=joint(r+f+m+m3)
    v2='–' if e=='1' else '0' if e=='0' and z=='0' and k[0]=='0' else '?'
    v3='–' if v2 in '–0' or z=='0' else '0' if k=='10' else '?'
    v4='–' if e=='0' else '?' if e!='1' else joint(z+k[1]) if k[1] in '01?' else '?'
    return dict(zip('E1 E2 E3 E4 E5 E6 E7 E8 M1 M2 M3 M4 V1 V2 V3 V4 Q1 Q2 Q3 Q4 Q5 Q6 Q7 F1 F2 F3 F4 F5 F6 T1 T2 K1 K2'.split(),r+e+joint(r+f)+m+m3+m4+'?'+v2+v3+v4+d[:7]+f+t+k))
def report(pairs,raw):
    rows={n:scores(v) for n,v in raw.items()}
    out={}
    for i in range(2):
        out[str(i)]={k:{x:sum(rows[p[i]][k]==x for p in pairs) for x in '10?–GM'} for k in next(iter(rows.values()))}
    labels=[{'01':'改善','10':'退步','11':'同過','00':'同失'}.get(rows[a]['E7']+rows[b]['E7'],'未知') for a,b in pairs]
    return dict(rows=rows,groups=out,labels=labels)
