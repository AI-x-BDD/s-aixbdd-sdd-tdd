from lab import *
import statistics
stats=load('counts.json');m=['# 成本與版本','時間為對話牆鐘秒數中位數。Token 為 CLI 回報輸入含快取加輸出，非計費量。案例按四級標題計，不拆資料列。第一段用 T3 與 T4，第二段用首次完整稿及交付稿。無稿不計案例。閘門按實際對外展示次數，每個語意停止或整份計畫展示各一次，多題合併仍計一次。診斷投放不計閘門。','','|組|份數|秒|Token|有稿|首次案數|最終案數|閘門|','|---|---|---|---|---|---|---|---|']
a=['# 逐份判讀','案號連至複核或閘門。T3、T4 連至修訂產物。D 欄順序為 D1 至 D7，橫線為不適用。第二段 V 欄順序為 V1 至 V8。','','|組|位置|來源|舊位置|分數|證據|','|---|---|---|---|---|---|']
for tag in ['one','two']:
 g=load(tag+'-reveal.json')['groups']
 for k,rs in sorted(g.items()):
  name=k[:2]+'-A'+k[2] if tag=='one' else k
  z=[stats[l[0]] for l in rs.values()]
  m.append('|%s|%d|%.1f|%d|%d|%d|%d|%d|'%(name,len(z),statistics.median(x['seconds'] for x in z),sum(x['tokens'] for x in z),sum(bool(x['cases'][0]) for x in z),sum(x['cases'][0] or 0 for x in z),sum(x['cases'][1] or 0 for x in z),sum(x['gate'] for x in z)))
  for i,l in sorted(rs.items()):
   n=l[0];s='samples/'+n+'/';old=load('key.json')[n][3]
   if old:
    src='N%d %s'%tuple(load('provenance.json')[old][:2]);ref='[T3](%sT3.md) [T4](%sT4.md) '%(s,s);score=''.join(l[2:9]);link=s+'T2.md'
    old='[排除 '+old+'](../h2c-review/samples/'+old+'/T1.md)' if name.startswith('F2') else '['+old+'](../h2c-review/samples/'+old+'/T1.md)'
   else:
    src='第'+i+'對';old='—';ref='[首稿](%splan.md) [查核](%splan.verified.json) '%(s,s) if stats[n]['cases'][0] else '';link=s+'gate.md';score=''.join(l[1:9])
   a.append('|%s|[%s](%s)|%s|%s|%s|%s%s|'%(name,n,link,src,old,score,ref,' '.join(l[9:])))
put(q/'cost.md',('\n'.join(m)+'\n').encode());put(q/'scores.md',('\n'.join(a)+'\n').encode())
