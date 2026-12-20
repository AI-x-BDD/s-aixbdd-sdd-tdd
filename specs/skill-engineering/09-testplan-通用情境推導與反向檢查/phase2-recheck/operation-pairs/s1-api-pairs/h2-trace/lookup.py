from evidence import *
for n in sys.argv[2:]:
 src=original(n);idx=next(x['title'].split()[0] for x in rows(src) if 'GAME_PAUSED' in x.get('預期輸出','') and re.search('首次保存|首次讀取保存|仍待 B|保存 result|savedGame 首讀',x['預期輸出']))
 print(n,idx)
 for stage in sys.argv[1].split(','):
  for i,l in enumerate(body(n,stage+'.md').splitlines(),1):
   if re.search(idx+r'\b|28 ?秒|31 ?秒|第二列|兩席.*未到期|均未到期|皆未到期|原.*29 ?[秒s]|兩人都暫離',l) and re.search('落子|move|原案|原列|第二列|'+idx,l):print(i,l[:225])
