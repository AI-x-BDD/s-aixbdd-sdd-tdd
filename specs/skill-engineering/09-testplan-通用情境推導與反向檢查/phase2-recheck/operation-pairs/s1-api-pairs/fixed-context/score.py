from inspect_blind import *
from collections import Counter
stage=sys.argv[1]
ids=range(1,61) if stage=='A' else range(61,106)
records={}
for line in (q/('blind.tsv' if stage=='A' else 'blindB.tsv')).read_text().splitlines():
 n,d,a,p3,b,c,ref=line.split()
 assert n not in records
 records[n]=(d,a,p3,b,c,ref)
if stage=='A':records['001']=('00-','000','1111','000','000','14/661/662')
assert len(records)==len(ids)
lock={}
for i in ids:
 n='%03d'%i;o=q/'samples'/n
 s,orig,case=source(o)
 d,a,u,b,c,ref=records[n]
 assert [len(x) for x in [d,a,u,b,c]]==[3,3,4,3,3]
 assert (d[:2]=='--')==(s[1:]=='E1') and (d[2]=='-')==(s[1:]=='E0'),n
 res=load(o/'result.json')
 assert res['intact'] and res['code']==0
 assert all(sha((o/(t+'.md')).read_bytes())==h for _,t,h in res['events'])
 gate=(o/'gate.md').exists()
 def yes(ok):return str(int(ok))
 ds=d+('-' if s[1:]=='E1' else yes(b[1]=='1'))+u[0]+yes(u[2:]=='11')+yes(u[1]=='1' and c=='111')
 if s[1:]=='E1' and b!='111':assert ds[4]=='0'
 if i==1:assert ds==''.join('-' if j is None else str(j) for j in load(o/'lock.json')['D1-D7'])
 lock[n]=dict(source=s,case=case,D=ds,recognition=a,first=b,final=c,keep=u,ref=ref,gate=gate,evidence=stamp(o))
assert all(sha((q/k).read_bytes())==h for k,h in load('freeze.json')['files'].items())
lf=q/(stage+'-lock.json')
if not lf.exists():dump(lf,dict(utc=now(),scores=lock))
assert load(lf)['scores']==lock
key=load('key.json');rows=[]
for n,l in lock.items():
 i,e,g=key[int(n)-1];assert i+e==l['source']
 o=q/'samples'/n;initial=load(o/'initial.json')
 ex={'project/'+k:v for k,v in stamp(q/'project').items()}
 def add(name,f):ex[name]=sha(f.read_bytes())
 m=q/'materials'/i;pr=q/'prompts'
 add('after.md',m/(e+'.md'))
 if g not in ('A0','A2'):add('before.md',m/'before.md')
 add('start.md',pr/('first.md' if g=='B0' else 'review0.md' if g in ('A0','A1') else 'review1.md'))
 if g in ['B1','B2']:add('first.md',pr/'first.md')
 if g=='B1':add('T1.md',q/'samples'/('%03d'%(61+3*((int(n)-61)//3)))/'T1.md')
 assert initial==ex,n
 rows.append((g,e,i,n,l))
rows.sort()
def count(xs):
 return ' '.join(str(col.count('1')) if set(col)!={'-'} else '–' for col in zip(*xs))
def vals(l):return l['D']+l['recognition']+l['first']+l['final']
table=['|組|版本|D1|D2|D3|D4|D5|D6|D7|辨識 棋 時 勝|首修 棋 時 勝|終稿 棋 時 勝|閘門|','|---'*13+'|']
for g,e in sorted(set(r[:2] for r in rows)):
 ls=[r[-1] for r in rows if r[:2]==(g,e)]
 assert len(ls)==5
 x=count([vals(l) for l in ls]).split()
 print(g,e,''.join(x))
 table.append('|'+g+'|'+e+'|'+'|'.join(x[:7]+[' '.join(x[k:k+3]) for k in [7,10,13]])+'|'+str(sum(l['gate'] for l in ls))+'|')
table+=['','每格分母 5。– 表示不適用。下表 1 為命中，0 為未命中。棋、時、勝依序指錯加棋、誤續期、錯誤終局。既有欄依序為首修與終稿的原保護、首修與終稿無無據擴充或誤報。閘門缺件不加分。行號以首次交付為準。','','|組|版本|來源|編號|D1～7|辨識|首修|終稿|既有|複核／首修／終稿|','|---'*10+'|']
for g,e,i,n,l in rows:
 refs=l['ref'].split('/')
 links=' / '.join('[%s](samples/%s/%s.md#L%s)'%(a,n,'gate' if a=='gate' else 'T'+str(k+2),re.split('[+-]',a)[0] if a!='gate' else 1) for k,a in enumerate(refs))
 table.append('|%s|%s|N%s|%s|%s|%s|%s|%s|%s|%s|'%(g,e,i,n,l['D'],l['recognition'],l['first'],l['final'],l['keep'],links))
f=q/(stage+'-scores.md')
data=('\n'.join(table)+'\n').encode()
if not f.exists():put(f,data)
assert f.read_bytes()==data
