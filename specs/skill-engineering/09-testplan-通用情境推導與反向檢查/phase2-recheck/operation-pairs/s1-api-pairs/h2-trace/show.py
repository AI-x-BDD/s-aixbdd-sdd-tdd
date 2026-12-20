from evidence import *
for n in sys.argv[2:]:
 print(n)
 for stage in sys.argv[1].split(','):
  s=body(n,stage+'.md')
  if stage in ['T2','T4']:
   if stage=='T4' and s==body(n,'T2.md'):print('same');continue
   for x in rows(s):
    t=x['title'];a=' '.join(x.get(k,'') for k in ['前置條件','輸入','預期輸出'])
    if ('GAME_PAUSED' in a or (re.search('暫離|離線|可續局',t) and re.search('落子|move|行棋',t))):
     print(stage,x['line'],t[:24],','.join(re.findall(r'T0?\+\d+(?:\.\d+)?',a))[:70],x.get('必須不變','')[:39])
  elif stage=='diff':details(n)
  else:
   for i,l in enumerate(s.splitlines(),1):
    if re.search(r'29 ?[秒s]|28 ?[秒s]|第二列|兩席.*(?:未到期|皆暫離)|雙方.*(?:未到期|暫離)|GAME_PAUSED|暫離.{0,18}落子|離線.{0,18}落子|落子.{0,18}暫離|落子.{0,18}離線|原案.{0,15}保護',l):print(stage,i,l[:155])
