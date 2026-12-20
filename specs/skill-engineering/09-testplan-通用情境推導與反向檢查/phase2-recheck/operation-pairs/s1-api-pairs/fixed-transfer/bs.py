from extract_review import *
for z in sys.argv[1:]:
 n,*ls=z.split(',');s=get(n,'plan.md')
 print(n,[(i,l[:36]) for i,l in enumerate(s.splitlines(),1) if re.search('Service|服務層|其他候選|候選公開|候選邊界|無排程',l) and re.search('落子|play|Store',l)][:3])
 for x in extract(s):
  if str(x['line']) in ls:
   print(x['line'],' '.join(x['fields'].get(k,[0,''])[1][:88] for k in ('前置條件','輸入','觀測通道','預期輸出','必須不變')))
