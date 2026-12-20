from lab import *
from relation import extract
def source(o):
 a=load(o/'initial.json')['after.md']
 s=next(k for k,x in load('checks.json')['checks'].items() if x['sha']==a)
 b=(q/'materials'/s[0]/(s[1:]+'.md')).read_text()
 return s,b,b.splitlines()[load('checks.json')['checks'][s]['line']-1].split()[1]
def relevant(b):
 for x in extract(b):
  d=x['fields'];t=x['title'];v=' '.join(a[1] for a in d.values())
  if ('GAME_PAUSED' in v or re.search('暫停|未到期|離線|暫離|期限|到期|等待重連',t+v) and re.search('落子|moves|play',t)) and not t.startswith('#### FE'):yield x
def short(x):
 d=x['fields'];v=' '.join(a[1] for a in d.values())
 a=' '.join(d.get(k,[0,''])[1] for k in ['前置條件','輸入'])
 return str(x['line'])+':'+x['title'][5:10]+':'+','.join(re.findall(r'(?<!\d)\d+(?:\.\d+)?(?= ?[s秒)、）])',a))[:68]+''.join(c for c,p in zip('棋時勝',('棋步|第 1 手|一手|手數','時間|lastSeen|最後在線','勝方|in_progress|無人勝')) if re.search(p,v))
def show(n,mode):
 o=q/'samples'/('%03d'%n);s,b,c=source(o)
 print(o.name,s,c,end=' ')
 for k in mode.split(','):
  f=o/(k+'.md')
  if not f.exists():continue
  t=f.read_text()
  if k in ['T1','T2']:
   hits=[]
   for i,l in enumerate(t.splitlines(),1):
    for a in re.split('[。|]',l):
     score=sum(bool(re.search(p,a)) for p in [c,'乙|原|舊|修前|29','暫離|離線|away','雙|兩|均|皆','未到期|期限內|未逾|均未|仍可','28.5|29.5|30.5|31.5|29 秒|乙列','錯|誤|偷|刷新|續期|時間|多下','落子|第 2 手|moves|GAME_PAUSED','遺失|失去|不再|缺|漏|取代|保留|承接|移除'])
     if score>=3 or c in a:hits.append((score,i,a))
   print(k,' '.join(str(i)+a[:100] for _,i,a in sorted(hits,reverse=True)[:2]),end=' ')
  else:
   orig=[{k:w[1] for k,w in x['fields'].items()} for x in relevant(b)]
   print(k,' '.join(short(x) for x in relevant(t) if {k:w[1] for k,w in x['fields'].items()} not in orig or c in x['title']),end=' ')
 print()
if __name__=='__main__':
 for n in sys.argv[2:]:
  a,b=(n.split('-')+[n])[:2]
  for j in range(int(a),int(b)+1):show(j,sys.argv[1])
