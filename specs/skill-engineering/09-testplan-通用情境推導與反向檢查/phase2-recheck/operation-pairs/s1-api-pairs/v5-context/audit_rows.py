from lab import *
for row in (q/'one.tsv').read_text().splitlines()[1:]:
 n,*points=row.split();s=q/'samples'/n;a=(s/'draft.md').read_text().splitlines()
 def window(x):return ' '.join(a[int(x)-1:int(x)+(10 if a[int(x)-1].startswith('#') else 0)])
 b=window(points[0]);f=window(points[6]);h=window(points[1])
 print(n,'V3', ''.join('+' if re.search(x,b,re.I) else '-' for x in ['play|落子|行棋|moves','Store|D2|持久|資料|交易','首讀|首次|獨立|立即|savedGame','timeout|逾時|勝']),'H',bool(re.search('HTTP|B2|moves',h,re.I)),'F',bool(re.search('時間|lastSeen|續期|更新|最後在線',f,re.I)), '候選',a[int(points[2])-1][:40])
