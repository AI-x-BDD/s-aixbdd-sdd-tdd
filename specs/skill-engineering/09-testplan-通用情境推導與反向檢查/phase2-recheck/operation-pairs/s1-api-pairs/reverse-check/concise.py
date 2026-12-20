from extract_review import *
for n in sys.argv[1:]:
 f=get(n,'findings.md');b=(q/'feeds'/n).read_text();print(n, next((l[:18] for l in b.splitlines() if '29 秒當刻' in l or 'T0+29 s 才' in l or 'T+29 秒，小華 呼叫' in l or 'A 最後同步 T0+1 秒，B 最後同步 T0+2' in l or 'T+29 秒由小華持' in l), '正常' if any('GAME_PAUSED' in l and re.search('首次保存|首次讀取保存|仍待 B|保存 result|savedGame 首讀',l) for l in b.splitlines()) else '缺'))
 for i,l in enumerate(f.splitlines(),1):
  for s in re.split('[。；|]',l):
   if re.search('29 ?[秒s]|T0\\+1 秒|GAME_PAUSED|BE-(24|32|34|42)\\b|(?:暫離|離線|可續局|未到期|有資格|期限內|暫停).{0,20}(?:落子|move|當手|當前)|(?:落子|move|當手|當前).{0,20}(?:暫離|離線|可續局|未到期|有資格|期限內|暫停)',s):print(i,s[:120])
