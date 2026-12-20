from summary import *
for arg in sys.argv[1:]:
 j=int(arg);o=q/'samples'/('%03d'%j)
 if not (o/'T2.md').exists(): print(j,'gate?');continue
 s,b,c=source(o)
 print(j,s,end=' ')
 t=(o/'T2.md').read_text()
 for h,l in enumerate(t.splitlines(),1):
  if re.search('反例|僅在|只在|若只有|若錯|具體錯誤|錯誤實作|錯誤版本|錯誤可|可漏|漏網|承接原|兩列皆|兩列均|同前提|同一前提|同條件|原保護|同樣前提|失去|等價保留|遺失',l) and re.search('續期|落子|第 2 手|棋步|誤判|只在兩|兩席|雙方|暫離|兩人|雙席|原案',l) and re.search('兩席|未到期|雙席|雙方|都未|均未|皆未|29 秒|29 s|原案|兩人|修前|同前提|相同前提|同條件|同一前提|同樣前提|兩列',l):
   print(str(h)+''.join(a for a,p in zip('MTS',('第 ?2 手|加棋|放行|接受|誤收|接納|落下|多一手|200|新增棋步','續期|lastSeen|時間|時間戳|時戳|刷新|在線確認','勝|終局|裁定|void|timeout')) if re.search(p,l)),end=' ')
 for k in ['T3','T4']:
  f=o/(k+'.md')
  if not f.exists():continue
  t=f.read_text()
  print(k,end=':')
  for x in relevant(t):
   d=x['fields'];v=' '.join(d.get(y,[0,''])[1] for y in ['前置條件','輸入']);w=x['title']
   if not re.search('GAME_PAUSED|暫離|暫停|落子.*拒絕|離線.*落子',str(d.get('預期輸出'))+w):continue
   if not re.search('落子|moves|play|行棋|棋步',v+w):continue
   if re.search('4.999|^#### FE',v+w) or '同步後' in w:continue
   print(short(x),end=' ')
 print()
