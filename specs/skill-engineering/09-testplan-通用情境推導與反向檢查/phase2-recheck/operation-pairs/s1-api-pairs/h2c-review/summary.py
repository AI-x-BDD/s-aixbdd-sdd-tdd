from lab import *
g=load('reveal.json')['groups']
lines=['# 逐來源成績','每格為位置編號、T1、T2、T3、T4。前兩碼各代表辨識與反例，後兩個時點各記修復與最終完整。E1 不要求提出穿透反例及修復。橫線表示不適用。','|組|N1|N2|N3|N4|N5|','|---|---|---|---|---|---|']
for k,d in sorted(g.items()):
 ls=[d[str(i)] for i in range(1,6)]
 lines.append('|'+k+'|'+'|'.join(f'[{n}](samples/{n}/T1.md) {f}／{h}／{r}／{u}' for n,f,h,r,u,v,w in ls)+'|')
 assert all(x[5:]==['1','1'] for x in ls)
 for j in range(1,5):print(k,j,[sum(x[j][i]=='1' for x in ls) for i in range(len(ls[0][j]))])
lines+=['','[原始判讀](raw.tsv) · [匿名鎖分](lock.json) · [揭組](reveal.json) · [執行紀錄](integrity.json)','|位置|版本|自主|複核|首次修復|終稿|原保護|無誤報及無過度擴充|定位與備註|','|---|---|---|---|---|---|---|---|---|']
for l in (q/'raw.tsv').read_text().splitlines()[1:]:
 n,t,f,h,r,u,v,w,note=l.split(maxsplit=8)
 lines.append('|'+n+'|'+t+'|'+'|'.join(f'[{s}](samples/{n}/T{i}.md)' for i,s in enumerate([f,h,r,u],1))+f'|{v}|{w}|[{note}](samples/{n}/delta.json)|')
put(q/'scores.md',('\n'.join(lines)+'\n').encode())
