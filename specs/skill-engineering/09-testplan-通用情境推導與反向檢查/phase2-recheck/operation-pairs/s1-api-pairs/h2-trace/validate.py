from check import *
from offline import parse
def verify_rows():
 result={}
 for name,item in load('offline.json').items():
  i,t=name.split('-');s=(q/'materials'/i/(t+'.md')).read_text()
  row=next(r for r in parse(s) if r['line']==item['line'])
  fixed=row['times'].get('必須不變',[])
  vals=row['times']['前置條件'][-2:]
  assert vals==load('proof.json')[name]['other'][1:]
  conflict=bool(fixed and fixed[-1]!=vals[0])
  result[name]=dict(second=vals,fixed=fixed,conflict=conflict,raw=item['raw'],reviewed=None if conflict else item['normalized'])
 for l in (q/'A.tsv').read_text().splitlines()[1:]:
  n,_,_,_,_,_,a,b,*_=l.split()
  for k,num in [('T2',a),('T4',b)]:
   x=next(r for r in parse(body(n,k+'.md')) if r['line']==int(num))
   assert 'GAME_PAUSED' in x['fields']['預期輸出']
   result[n+k]=x
 return result
a=verify_rows();assert a==verify_rows()
print([k for k,v in a.items() if v.get('conflict')])
dump('crosscheck.json',a)
