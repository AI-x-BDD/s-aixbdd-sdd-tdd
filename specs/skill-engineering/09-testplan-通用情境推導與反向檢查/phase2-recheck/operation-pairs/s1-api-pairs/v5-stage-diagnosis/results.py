from reveal import *
def ref(n,k,label):
 return f'[{label}](samples/{n}/{k}.md)'
def cell(n,s):
 i=caseid(s)
 l=next(l for cid,l,t in cases(n,'plan') if cid==i)
 return ('缺，參照 ' if s.startswith('-') else '')+f'[{i}](samples/{n}/plan.md#L{l})'
lines=['# 第 09 輪｜V5 匿名樣本核對表','','每列連回首次可見的原始文件。原件中若有絕對暫存路徑，請改由本表開啟封存副本。[判準](rubric.md) · [鎖分](scores.lock.json) · [揭示紀錄](revealed.json)。','',
'## 首次完整稿與計分','','V 欄依序為 V1、V2、V3、V4、V5、V8，1 為通過，0 為未達。五位碼為同步、拒絕落子、離房、發訊及狀態差異。短線表無完整文件，不加分。ABC 同一案例，HTTP 欄另列整合保護，04、10 為不同角色。格式數字是首次稿 → 交付稿的 findings。編號連到閘門。','',
'| 位置 | 組別 | V | 五位碼 | ABC | HTTP | 格式 | 檔案 | 核對 |','|---|---|---|---|---|---|---|---|---|']
for n,v,flags,abc,http,first,last in sc['rows']:
 group=next(k for k,g in groups.items() if n in g)
 if n not in ids:
  label=ref(n,'gate',n) if n=='07' else n
  lines.append(f'| {label} | {group} | — | — | — | — | — | — | '+('選案前待決' if n=='07' else '缺 07 初稿，未執行')+' |');continue
 row=js[n]
 links=ref(n,'plan','首次')+'／'+ref(n,'delivery','交付')+f'／[查核](samples/{n}/result.json)'
 lines.append('| '+' | '.join([ref(n,'gate',n),group,v,flags,cell(n,row[0]),cell(n,'b'+row[1]),f'{first} → {last}',links,row[-1]])+' |')
lines+=['','## V5 五項逐案定位','','缺項附最接近的案例，供核對缺少哪個角色或斷言。狀態差異欄應合併閱讀 ABC 與同份計畫的其他資料列。每份計畫均依原輸入評估，未使用後補的停機判定規則。','','| 位置 | 同步續期 | 拒絕落子 | 離房 | 發訊 | 狀態差異 |','|---|---|---|---|---|---|']
for n in ids:lines.append('| '+n+' | '+' | '.join(cell(n,j) for j in js[n][2:7])+' |')
lines+=['','## 合併前、初稿、反查、核對與交付','','候選欄專看是否有暫離未到期者遇對手已到期而直接離房的可辨識反例，非完整 V5。其餘階段為五位碼。B 只收到相同初稿，不取得候選清單。A0 沒有階段快照。D6 只比較 P2-7 到首次完整稿的 V5 保護。','','| 位置 | 來源 | 候選 | P2-5 | P2-6 | P2-7 | 首次稿 |','|---|---|---|---|---|---|---|']
for n,(c,*bits) in st.items():
 cand='—' if c=='.' else '[{}](samples/{}/candidates.md#L{})'.format('未見' if c.startswith('-') else '有',n,c.lstrip('-'))
 lines.append('| '+' | '.join([n,key[n][1] or '自產',cand]+[ref(n,k,b) for k,b in zip(['draft','review','checked','plan'],bits)])+' |')
lines+=['','## B 配對與初稿完整性','','每對以 draft.md 的 SHA-256 對回原稿。左欄為 A 的初稿，兩臂各列反查後的五位碼。空缺保留原位置。','','| 原稿 | 組別 | B0 | B1 | 同稿 SHA-256 |','|---|---|---|---|---|']
for n in sorted(i for i in key if key[i][0] in ('A1','A2')):
 pair=sorted((arm,j) for j,(arm,src) in key.items() if src==n)
 if n=='07':
  lines.append('| 07 | A2 | 25 無法執行 | 24 無法執行 | — |');continue
 h=get(n)['draft'][0];assert all(get(j)['draft'][0]==h for arm,j in pair)
 lines.append('| '+' | '.join([ref(n,'draft',n+' '+st[n][1]),key[n][0]]+[ref(j,'review',j+' '+st[j][2]) for arm,j in pair]+['`'+h+'`'])+' |')
(q/'results.md').write_text('\n'.join(lines)+'\n')
for g,ns in sorted(groups.items()):
 ran=[n for n in ns if n in st]
 cover=lambda k:sum(st[n][k]=='11111' for n in ran)
 print(g,len(ran),[cover(k) for k in [1,2,3,4]],'lost',sum(sum(x=='1' and y=='0' for x,y in zip(st[n][1],st[n][2])) for n in ran),'gained',sum(sum(x=='0' and y=='1' for x,y in zip(st[n][1],st[n][2])) for n in ran),'issues',sum(issues(n,'firstCheck') for n in ns if n in ids))
