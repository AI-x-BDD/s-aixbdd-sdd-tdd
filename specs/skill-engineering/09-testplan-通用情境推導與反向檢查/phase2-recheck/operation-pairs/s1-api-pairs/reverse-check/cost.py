from lab import *
import statistics
d=load('integrity.json')['runs'];g={}
for n,(a,i,m) in load('key.json').items():
 k=a if n[0] in 'DN' else n[0]+a[-1]
 g.setdefault(k,[]).append(n)
rows=['# 用量與完整性','每列為同組總計，時間為對話牆鐘中位數。Token 為 CLI 回報輸入含快取加輸出。案例依首份正式文件的四級標題計數，診斷則依修後規劃。無稿不計入案例數。每份秒數、案例數、重連訊息數、各次雜湊與查核見 [integrity.json](integrity.json)。','|組|對話|秒|Token|有稿|案例|','|---|---|---|---|---|---|']
for k,ns in sorted(g.items()):
 ls=[d[n] for n in ns];rows.append('|%s|%s|%.1f|%s|%s|%s|'%(k,len(ls),statistics.median(z['seconds'] for z in ls),sum(z['tokens'] for z in ls),sum(z['cases']!=None for z in ls),sum(z['cases'] or 0 for z in ls)))
rows+=['','|位置|秒|Token|案例|首次 findings|交付 findings|','|---|---|---|---|---|---|']
for n,z in sorted(d.items()):
 rows.append('|[%s](samples/%s/run.json)|%s|%s|%s|%s|%s|'%(n,n,z['seconds'],z['tokens'],z['cases'] or '—',z.get('plan',[0,'—'])[1],z.get('delivery',[0,'—'])[1]))
put(q/'cost.md',('\n'.join(rows)+'\n').encode())
