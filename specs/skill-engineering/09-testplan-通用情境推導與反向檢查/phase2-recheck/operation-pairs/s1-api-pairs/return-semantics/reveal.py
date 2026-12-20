from setup import *
import csv
subprocess.run(['shasum','-a','256','-c','scores.lock'],cwd=q,check=True,stdout=subprocess.DEVNULL)
key=json.loads((q/'key.json').read_text())
a=['# 逐份結果','','原組使用第四版及原封存規格。補充組只在 FR-010 加入已確認的返回規則。相鄰兩份一對。編號連到首次非空閘門，案例連到首次完整稿。1 代表符合，0 代表未達，無稿列 0，不推定案例有執行。對照 V1 表示未列待決，V5 僅作相同判準比對。','']
for s in ['s2','s6']:
 rows=list(csv.reader((q/(s+'.tsv')).read_text().splitlines(),delimiter='\t'))
 cols=7 if s=='s2' else 4
 a+=['## '+s.upper(),'']
 for version in ['v4','experiment']:
  ids=[r for r in rows[1:] if key[r[0]]==version]
  print(version,[r[0] for r in ids],{rows[0][i]:sum(int(r[i]) for r in ids) for i in range(1,cols)})
 for r in rows[1:]:
  n=r[0]
  if s=='s2' and r[8]!='無':
   body=(q/(n+'-full.md')).read_text()
   for i in [8,9]:
    ix=body.index('#### '+r[i]+' ')
    line=body[:ix].count('\n')+1
    r[i]=f'[{r[i]}]({n}-full.md#L{line})'
   r.append(f'[交付]({n}.md)')
  elif s=='s2':r.append('無')
  r.append(f'[核對]({n}.json)')
  r[0]=f'[{n}]({n}-gate.md)';r.insert(1,'原' if key[n]=='v4' else '補充')
 rows[0].insert(1,'組')
 if s=='s2':rows[0].append('交付稿')
 rows[0].append('異動')
 a+=['| '+' | '.join(rows[0])+' |','|'+' --- |'*len(rows[0])]+['| '+' | '.join(r)+' |' for r in rows[1:]]+['']
(q/'results.md').write_text('\n'.join(a))
