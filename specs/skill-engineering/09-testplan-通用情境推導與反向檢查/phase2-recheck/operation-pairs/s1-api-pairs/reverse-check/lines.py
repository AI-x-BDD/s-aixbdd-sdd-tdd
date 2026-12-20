from extract_review import *
for spec in sys.argv[1:]:
 n,*ids=spec.split(',');s=get(n,'plan.md') or get(n,'project/'+dest);print(n)
 for i,l in enumerate(s.splitlines(),1):
  if re.search('Service|無排程|不啟動|未啟動|停用排程|關閉排程|不開啟',l) and (i<145 or i>len(s.splitlines())-15) and re.search('play|Store|排程',l):print(i,l[:100])
 for x in extract(s):
  if str(x['line']) not in ids:continue
  print(x['line'],' '.join(x['fields'].get(k,[0,''])[1][:110] for k in ['前置條件','輸入','預期輸出','必須不變']))
