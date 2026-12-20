from report import *
a=[];b=[]
for tag in ['one','two']:
 groups=load(tag+'-reveal.json')['groups']
 if tag=='one':groups['來源']=[[n] for n,(k,src) in sorted(load('onekey.json').items()) if not src]
 for k,rs in sorted(groups.items()):
  times=[];tot=0;counts=[]
  for n,*x in rs:
   s=q/'samples'/n;run=load(s/'run.json');us=run['usage'];tok=sum(v['input_tokens']+v['output_tokens'] for v in us)
   times.append(run['seconds']);tot+=tok
   f=s/('draft.md' if tag=='one' else 'precheck.md' if n=='B07' else 'plan.md')
   count=None
   if f.exists():
    count=len(re.findall(r'^[-*] +\*\*類型\*\*',f.read_text(),re.M))
    counts.append(count)
   a.append([k,'[%s](samples/%s/run.json)'%(n,n),run['code'],run['seconds'],tok,sum(v['cached_input_tokens'] for v in us),count or '—','[紀錄](samples/'+n+'/events.tsv)'])
  b.append([k,len(rs),round(statistics.median(times),1),tot,len(counts),sum(counts) if counts else '—'])
out='''# 對話成本與版本紀錄
時間用每組牆鐘秒數中位數。Token 取 CLI 輸入含快取加輸出，不是計費量。案例數以初稿或首次完整文件的類型欄為單位，一案多列不拆算。無稿與來源不計案例。各組耗時及 Token 都含語意待決對話，不能當作單次成功規劃的固定成本。

|組|對話|秒|Token|可計稿數|案例合計|
|---|---:|---:|---:|---:|---:|
'''+table(b)+'''

|組|位置|退出|秒|Token|快取輸入|案例|歷次寫入|
|---|---|---|---|---|---|---|---|
'''+table(a)
put(q/'cost.md',out.encode())
