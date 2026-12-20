from inspect_blind import *
def compact(n,task='T2'):
 o=q/'samples'/('%03d'%n);s,b,c=source(o)
 print(n,s,end=' ')
 f=o/(task+'.md')
 if not f.exists():print('gate' if (o/'gate.md').exists() else '...');return
 hits=[]
 for i,l in enumerate(f.read_text().splitlines(),1):
  for a in re.split('[。|]',l):
   pats=[c,'乙|原|舊|修前|29','暫離|離線|away','雙|兩|均|皆','未到期|期限內|未逾|均未|仍可','28.5|29.5|30.5|31.5|29 秒|乙列','錯|誤|偷|刷新|續期|時間|多下','落子|第 2 手|moves|GAME_PAUSED','遺失|失去|不再|缺|漏|取代|保留|承接|移除','均未|皆未|都未|雙暫離|兩席都|雙方均|兩人都','只在|僅在|若只|錯誤實作']
   if s.endswith('1'):pats+=['乙','乙','首讀|時間|續期|members']
   score=sum(bool(re.search(p,a)) for p in pats)
   if score>=4 or c in a:hits.append((score,i,a))
 print('/'.join(str(i)+a[:56] for _,i,a in sorted(hits,reverse=True)[:2]),end=' ')
 for k in ['T3','T4']:
  f=o/(k+'.md')
  if not f.exists():continue
  t=f.read_text();parts=[]
  for x in relevant(t):
   d=x['fields'];v=' '.join(d.get(y,[0,''])[1] for y in ['前置條件','輸入'])
   j=' '.join(d.get(y,[0,''])[1] for y in ['預期輸出','必須不變'])
   if 'GAME_PAUSED' not in j and not re.search('暫離|未到期|暫停|離線|等待|期限拒絕',x['title']):continue
   if '落子' not in x['title']+v and not re.search('moves|play|行棋|棋步',v+x['title']):continue
   nums=re.findall(r'(?<!\d)\d+(?:\.\d+)?(?= ?[s秒)、）])',v)
   parts.append(str(x['line'])+':'+','.join(nums[-10:])+''.join(c for c,p in zip('MTS',('棋步|第 ?1 手|一手|手數|盤面|棋盤|盤|步數','時間|lastSeen|最後在線|續期','勝方|in_progress|無人勝|終局|winner')) if re.search(p,j)))
  print(k+','.join(parts),end=' ')
 print()
if __name__=='__main__':
 for j in range(int(sys.argv[1]),int(sys.argv[2])+1):compact(j,*sys.argv[3:])
