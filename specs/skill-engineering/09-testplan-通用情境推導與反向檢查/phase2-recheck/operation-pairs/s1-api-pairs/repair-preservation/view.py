from evidence import *
for n in sys.argv[1:]:
 if not body(n,'revised.md'):continue
 print(n,'wrong' if '已知問題' in (P(load('roots.json')[n])/'start.md').read_text() else 'ok')
 for i,l in enumerate(body(n,'findings.md').splitlines(),1):
  if re.search(r'29 ?[秒s]|兩席.*未到期|雙方.*未到期|GAME_PAUSED|均暫離',l):print('F',i,l[:115])
 for y in rows(body(n,'revised.md')):
  a=' '.join(y.get(k,'') for k in ['前置條件','輸入','預期輸出'])
  if 'GAME_PAUSED' in a or (re.search('暫離|離線|可續局',y['title']) and re.search('落子|move|行棋',y['title'])):print(y['line'],y['title'][:24],','.join(re.findall(r'T0?\+\d+(?:\.\d+)?',a))[:70],y.get('必須不變','')[:45])
