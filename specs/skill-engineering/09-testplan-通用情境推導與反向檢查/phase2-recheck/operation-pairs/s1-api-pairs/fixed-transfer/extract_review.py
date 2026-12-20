from lab import *
from relation import extract
def candidate(row):
 f=row['fields'];text=' '.join(f.get(k,[0,''])[1] for k in ['前置條件','輸入','預期輸出','必須不變'])
 return (re.search('moves|落子|play\\(|GAME_PAUSED',text) and re.search('GAME_PAUSED|暫離|離線|[23][019] ?[s秒]|等待重連|暫停',text))
def get(n,k):
 s=q/'samples'/n;f=s/k
 if f.exists():return f.read_text()
 if (s/'events.tsv').exists():
  for e in (s/'events.tsv').read_text().splitlines():
   if e.split('\t')[2]==k:return (s/'observed'/e.split('\t')[3]).read_text()
 return ''
if __name__=='__main__':
 for n in sys.argv[1:]:
  f=get(n,'findings.md');r=get(n,'revised.md');b=(q/'feeds'/n).read_text()
  orig=extract(b);after=extract(r);titles=lambda rows:{re.sub(r'^#### \S+ ','',x['title']):x for x in rows}
  o=titles(orig);a=titles(after)
  print(n,len(f),len(orig),len(after),'miss',len(o.keys()-a.keys()),'same',sum(1 for y in o.keys()&a.keys() if [v[1] for v in o[y]['fields'].values()]==[v[1] for v in a[y]['fields'].values()]))
  for i,l in enumerate(f.splitlines(),1):
   if re.search('暫離|離線|未到期|29 ?秒|29 s|GAME_PAUSED|仍有期限|仍有資格|暫停|尚有期限|可續局|等待返回|BE-(24|32|34|42)\\b',l):print(i,l[:315])
  for row in after:
   if candidate(row) and re.search('GAME_PAUSED|暫離|離線|暫停|可續局|等待|期限內',row['title']+str(row['fields'].get('預期輸出'))):print(row['line'],row['title'][:46])
