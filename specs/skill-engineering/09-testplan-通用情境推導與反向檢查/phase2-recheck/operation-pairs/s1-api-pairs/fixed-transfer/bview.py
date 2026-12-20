from extract_review import *
for n in sys.argv[1:]:
 print(n)
 s=get(n,'plan.md') or get(n,'project/'+dest)
 for i,l in enumerate(s.splitlines(),1):
  if re.search('候選|公開邊界|Service.*Store|Store.*Service',l) and i<170:print(i,l[:75]);break
 for x in extract(s):
  t=x['title'];data={k:v[1] for k,v in x['fields'].items()};u=str(data)
  if ('FR-010' in u or 'GAME_PAUSED' in u or '最後在線' in u or '到期' in t) and '#### FE' not in t:print(x['line'],t[5:][:42])
