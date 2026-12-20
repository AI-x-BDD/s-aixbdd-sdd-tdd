from extract_review import *
for n in sys.argv[1:]:
 print(n,end=' ')
 for x in extract(get(n,'revised.md')):
  d={k:v[1] for k,v in x['fields'].items()}
  a=d.get('前置條件','');b=d.get('輸入','');c=d.get('預期輸出','');u=d.get('必須不變','')
  if ('GAME_PAUSED' in c or ('暫停' in c and re.search('落子|move|play',x['title']+b))) and re.search('30 ?[s秒]|29 ?[s秒]|暫離|可續局|期限|暫時離線|到期',a+b+x['title']):
   print(x['line'],x['title'][:32],','.join(re.findall('T0?\\+\\d+\\.?\\d*',a+b))[:43],c[:50],u[:50],end=' / ')
 print()
