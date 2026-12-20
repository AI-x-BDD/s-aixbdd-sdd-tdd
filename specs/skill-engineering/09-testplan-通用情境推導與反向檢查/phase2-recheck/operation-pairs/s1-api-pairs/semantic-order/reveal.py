from setup import *
import csv,re
key=json.loads((q/'key.json').read_text())
checks=json.loads((q/'verified.json').read_text())['firstChecks']
a=['# 匿名鎖分後的逐份對照','','依原始編號，相鄰兩份一對。版本 A 為第四版，B 為隔離實驗。各列編號連到首次非空閘門紀錄。首次稿取第一份已寫到風險章的可見計畫。較早的分段寫入及後續修訂見 [時間序列](events.tsv) 與 [原件](observed/)。原文的暫存路徑指向當次隔離環境，輸入可從 [原封存](../inputs.zip) 還原。','']
for s in ['s6','s2']:
 rows=list(csv.reader((q/(s+'.tsv')).read_text().splitlines(),delimiter='\t'))
 rows[0].insert(1,'組')
 if s=='s2':rows[0]+= ['首次稿 findings','交付稿','檔案比對及交付查核']
 else:rows[0]+=['檔案比對']
 for r in rows[1:]:
  n=r[0];r[0]=f'[{n}]({n}-gate.md)';r.insert(1,'A' if key[n]=='v4' else 'B')
  if s=='s2':
   if n in checks:
    f=q/(n+'-full.md');body=f.read_text()
    for i in [5,6]:
     line=body[:body.index('#### '+r[i]+' ')].count('\n')+1
     r[i]=f'[{r[i]}]({f.name}#L{line})'
    r.extend([str(len(json.loads(checks[n]['stdout'])['findings'])),f'[計畫]({n}.md)'])
   else:r.extend(['—','—'])
  r.append(f'[核對]({n}.json)')
 a+=['## '+s.upper(),'','| '+' | '.join(rows[0])+' |','|'+' --- |'*len(rows[0])]+['| '+' | '.join(r)+' |' for r in rows[1:]]+['']
(q/'results.md').write_text('\n'.join(a))
