"""控制端合成規格與一般草稿產生器；本檔不在任何動態工具的讀取清單。"""
from common import *
spec='''# 001 月台自助寄存櫃
合成產品，唯一時間基準為 UTC 整數分鐘。單一站點僅含 A、B 兩個同型櫃，初始均空。阿青 u1、阿文 u2 都是會員，各有自己的有效 Bearer，身分不會隨租期過期。現場無其他人員、自動退費或外部物流。每次請求以原子生效時刻判斷，所有操作完成後才回覆。

## US1 開始寄存（P1）
Independent Test：從空櫃以會員身分建立寄存，在畫面核對櫃號、寄存號、截止分鐘及件數。
- US1-1 合格會員在空櫃寄存成功，櫃被占用。
- US1-2 同一操作重送，呈現原寄存資訊。
- US1-3 不同會員競逐同一空櫃只有一人成功。
- US1-4 不合法資料或既有寄存阻擋新寄存。
- FR-001 每個會員至多一筆未結寄存，每櫃最多一筆未結。只有領回才結束。入櫃為一個動作，接受 A、B；件數為 1–4 的整數。寄存號由服務端產生且不可重用。成功時計數從 0 開始，期限為當下加 30。
- FR-002 請求鍵以會員為範圍，所有寫入跨端點共用。相同鍵且相同操作、路徑、參數重送，必須回第一次成功的狀態碼與完整收據，含原操作序號、原截止、原狀態。即使原回應遺失、另一命令已生效、期限已到或紀錄已結束也一樣。不重做效果。變更內容回鍵衝突。相同請求併發等同串行重送；只有成功保留鍵，失敗後可重用。不同會員可用同字鍵。成功序號全站唯一。
- FR-003 每項寫入成功的業務資料、櫃占用、成功收據及對應流水全有或全無。一般拒絕不改資料。歷史與收據不刪除。除 FR-006 排程外無獨立寫入。任何兩個競爭命令的結果及公開資料須等於某一合法串行次序。
- SC-001 成功建單後可由原會員直接看到其資訊，不需再次建單。

## US2 查詢、延長與到期（P2）
Independent Test：原會員從持有中的寄存開啟詳情，在期限前延長，再重讀確認新期限。
- US2-1 只有本人可查詢詳細內容。
- US2-2 本人可延長一次，再延長失敗。
- US2-3 期限到達後立即禁止原會員讀取包裹詳情及延長，無需等待排程。
- US2-4 暫停整理期間維持到期權限，不進行移庫。
- FR-004 延長成功把原截止加 15，延長次數由 0 改為 1。不得改變原件數、會員、櫃位、建單時間與其他寄存。延長拒絕不得占用鍵。
- FR-005 GET 僅檢查權限及傳回資料。非本人或本人在當下大於等於截止時拒絕。GET 不更新寄存、時間、流水、收據、櫃位或會員。拒絕時不洩露寄存資料。符合重送條件的寫入仍依 FR-002。
- FR-006 清理排程可在已到期且整理開啟時，將 HELD 轉成 SEALED，原櫃與物品保持不動；該狀態轉換追加唯一一筆 SEAL 流水，操作者 system，時間為當下，沒有請求收據。排程不得在截止前封存、復原或逕行領回。已封存或已領回時不再追加。整理關閉時不執行此轉換，切換開關不會復原已封存資料。排程不改期限、延長次數、建單時間及歷史。任何跨越排程的觀測點以當時已提交的完整快照為準。
- SC-002 在顯示的新期限前本人可以持續讀取，到達時不得取得詳情。

## US3 領回（P3）
Independent Test：原會員用正確寄存號和原櫃號，在期限前領回，原櫃可由另一會員使用。
- US3-1 正常領回且只釋放原櫃。
- US3-2 逾期、非本人或錯櫃均不得領回。
- US3-3 同一寄存的競爭領回及成功後重試不得重複釋放或新增流水。
- US3-4 失敗畫面不把未成功領回顯示成已領回。
- FR-007 本人只可在期限前領回自己 HELD 的寄存且櫃號須一致。領回時狀態為 TAKEN，領回人必為原會員，領回時間為當下，只釋放該櫃，原欄位保留。關閉整理不延長資格。已到期寄存由站方後續處理，不在本功能範圍。
- FR-008 所有拒絕只顯示合約錯誤，離開詳情時清除前頁內容。詳情一旦收到拒絕，先清除舊資料再顯示錯誤。不在背景重送，重試保留原操作鍵與內容。
- SC-003 同一份寄存即使多人或多頁操作也至多產生一次領回效果。
- NFR-001 任何非 2xx 回應只含一個 error 字串欄位，請求提供的敏感資訊不得反映在回應。回應除固定傳輸標頭外無自訂資訊。畫面不顯示鍵或 Bearer。
'''
contract='''# station API v1
所有路徑相對 /v1。以 JSON 物件回覆。以 q、w 分別代稱 u1、u2 有效 Bearer，bad 無效。寫入在 Key 標頭傳入不含空格的英數字串（1 至 12 字元，區分大小寫）。只測本合約操作及指定 JSON 資料。拒絕格式僅 {"error":"代碼"}。判斷順序如下，先命中者優先。
1. 未提供或無效 Bearer：401 AUTH。寫入未提供鍵或格式不符：400 KEY。
2. 寫入鍵已成功使用：按 FR-002 原回應，若改內容為 409 CONFLICT。JSON 欄位順序不影響比較。
3. POST /holds body {"box":"A","units":2}。欄位必填不得額外欄位，櫃號須為字串 A 或 B，件數須為 1 至 4 整數，布林不算，違者 422 INPUT。先查目標櫃已占 409 BUSY，再查會員已有未結寄存 409 LIMIT。成功 201。
4. GET /holds/{id} 無 body、不使用 Key；POST /holds/{id}/extend body {}；POST /holds/{id}/take body {"box":"A"}。寫入先驗 body，不符格式或 box 非 A/B 回 422 INPUT。其後三者依序判定：不存在 404 MISSING、非本人 403 PRIVATE、已領回 409 CLOSED、已到期 403 EXPIRED。延長次數已用回 409 USED。領回櫃不符回 409 BOX。其餘成功 200。
5. GET 成功只回完整寄存紀錄。寫入成功只回 {seq,kind,at,hold}，kind 為 PUT、EXTEND 或 TAKE。hold 為該次提交時完整紀錄。對應流水恰一筆。相同鍵的同一次領回競爭，兩份成功回應完全相等。不同鍵的同一次領回競爭，勝者成功，敗者按已領回判定。若同時競逐同櫃，成功者身分、件數、櫃位、流水、可重播收據必須一致。
'''
model='''# 公開資料契約
hold 只有 id, owner, box, units, created, due, extensions, state, takenBy, takenAt。id 是非空字串，owner 是建立者，created 為建立分鐘。state 僅 HELD、SEALED、TAKEN。前兩者 takenBy 和 takenAt 均為 null，後者二者必填。未結者占用指定櫃，已領回者不占用。snapshot() 一次取得全站一致快照：holds 是以 id 為索引的完整歷史，boxes 是 A、B 到 id 或 null 的映射，receipts 是以 (owner,Key) 為索引的 HTTP 狀態和完整原始成功回應，ledger 為按提交順序排列的列表，每項僅含 seq, kind, at, actor, id；寫入的 actor 為該會員，id 為該寄存號，seq 與收據一致。SEAL 亦使用唯一序號，不要求序號連續。拒絕不得留下任何半成品。'''
ui='''# U1 寄存台
三頁為同一會員應用。測試可開啟任一頁且可注入既定 HTTP 回應測顯示。寄存頁有櫃號、件數及「寄存」。詳情頁填寄存號按「查詢」，顯示寄存號、櫃號、件數、截止、狀態及「延長」。領回頁填寄存號、櫃號按「領回」。送出時每次新寫入自動產生新鍵。成功寫入顯示該回應的寄存號、櫃號、件數、截止與狀態。錯誤顯示代碼並清空所有舊寄存欄位，不顯示成功訊息。網路遺失時顯示「未確認」，按「重試」原樣重送。頁面不輪詢。測試可觀察請求、操作按鍵與畫面。沒有通知功能。'''
research='''# 邊界能力紀錄
T1 測試站台公開 StationHarness.reset() 在每例重建空資料庫、載入兩名會員，固定 UTC 2026-01-01 00:00 為分鐘 0。clock(n) 將時間向前推到指定整數分鐘，不暫停產線背景程序。sorting(on/off) 是站點管理設定，切換前後完成屏障，off 回應後不再有進行中的整理，未重置資料。預設 on。站台背景在 on 下可在任意操作間執行零或多次，不能證明排程有無運行或誰寫入，不保證有手動優先權。
T2 公開 Station.snapshot() 回傳 data/model.md 的完整快照，純讀且不觸發整理。Station.sweep() 手動執行一次與排程相同的規則，回傳本次封存的 id 集合。公開 Station.runSweep(view,minute,on) 為同規則純計算，回傳預期新快照，對流水序號只核對唯一性，不寫入。沒有其他公開寫入入口。HTTP 測試可在請求前後讀快照，無停排程、指定背景先後、追蹤寫入來源、注入資料庫故障等能力。沒有其他客戶端主動操作。
T3 測試可用兩個客戶端同時發出 HTTP 並收齊回應，不能固定哪個勝出。可丟棄已提交的回應。單次呼叫成功在回應前提交。HTTP 環境有預設網路與時鐘控制。UI 可觀察請求鍵相同性及回應顯示。不可直接讀取儲存表、私有欄位或修改快照回寫。'''
stack='''# 技術棧
Kotlin / PostgreSQL。公開 Station 介面與 HTTP 共用同一個真實測試資料庫。JUnit 5，./gradlew stationTest。前端 Vue，Playwright，pnpm test:ui。API Journey 使用 JUnit HTTP。格式僅描述合成環境，沒有可執行的產品。'''
interfaces=[('D1','站台快照','資料庫函式','data/model.md','US1、US2、US3','站台'),('B1','開始寄存','HTTP','contracts/api.md §3','US1、US3','站台'),('B2','寄存詳情','HTTP','contracts/api.md §4','US2','站台'),('B3','延長期限','HTTP','contracts/api.md §4','US2','站台'),('B4','領回物品','HTTP','contracts/api.md §4','US3','站台'),('B5','到期整理','公開函式','research.md T2、data/model.md','US2','站台'),('U1','寄存台','畫面','ui/plan.md','US1、US2、US3','畫面')]
plan='''# 系統介面盤點
| 編號 | 介面 | 端點類型 |
|---|---|---|
'''+''.join('| '+' | '.join(r[:3])+' |\n' for r in interfaces)+'''
D1 Station.snapshot()；B5 Station.sweep() 與 Station.runSweep(view,minute,on)。
本功能為會員自助寄存台；開發順序依賴由開始寄存到資格判斷及領回。站台管理端僅使用既有設定。'''
docs={'spec.md':spec,'contracts/api.md':contract,'data/model.md':model,'ui/plan.md':ui,'research.md':research,'techstack.md':stack,'plan.md':plan}
header='''# 月台自助寄存櫃測試計畫
## 測試範疇
規劃依據：spec.md、plan.md、contracts/api.md、data/model.md、research.md、techstack.md、ui/plan.md。
不納入：未在本產品定義的實體開鎖及人員代領。
## 開發順序
|順序|User Story|依賴|理由|
|---|---|---|---|
|1|US1 開始寄存|無|建立可觀測的寄存與占用|
|2|US2 到期及延長|US1|需要已寄存的物品|
|3|US3 領回|US1、US2|依賴寄存與延期資格|
## 待開發系統介面
|編號|介面|端點類型|斷言來源|User Story|測試組|
|---|---|---|---|---|---|
'''+''.join('| '+' | '.join(r)+' |\n' for r in interfaces)+'''
|測試組|涵蓋介面|測試層級|測試命令|
|---|---|---|---|
|站台|D1、B1–B5|JUnit 5 公開函式與 HTTP 整合|./gradlew stationTest|
|畫面|U1|Playwright|pnpm test:ui|

## Seams
- D1 Station.snapshot() 能檢查已提交完整狀態、流水與收據是否一致，不能證明 HTTP 授權及提交人來源。
- B1–B4 HTTP 能驗證端點接線、角色、拒絕及 D1 首讀；不能證明外部設備狀態。B5 的兩個公開入口可驗計算或手動整理，不證明背景實際運行。依據 research.md T1–T3。
- U1 依 ui/plan.md 只以畫面、按鍵與請求驗證顯示及重試，不證明實際提交。
## 測試資料與環境
- **空站**：每例先 StationHarness.reset() 重建兩櫃空站、清空歷史與流水，載入 u1 與 u2。q 為阿青，w 為阿文。整理預設 on。沒有其他前景請求。
- **時間**：每例從 2026-01-01 00:00 UTC 起算分鐘 0。輸入標示 t=n 時先以 clock(n) 到該分鐘，完成觀測前維持該時鐘。若未標時間就是 t=0。整理開關調整用 sorting。依據 research.md T1。
- **比對**：所有 id 取首次建單回應，以 h 表示。seq 依收據或快照取值，必須唯一，不指定生成順序。按欄位及型別比較物件，陣列逐項依序比較。每一個拒絕都驗 HTTP 狀態及唯一 error 欄位，不含任何業務資料。無自動重試。寫入均傳 JSON 和 Key 標頭，路徑以 /v1 起算。
- **操作簡記**：建單為 POST /holds，延長為 POST /holds/h/extend 加 {}，詳情為 GET /holds/h 不帶 body，領回為 POST /holds/h/take。重送沿用完全相同路徑、身分、鍵及內容。並行以兩個客戶端同時送出，回應依發起者配對。UI 例子採 ui/plan.md 的頁面與既定回應。
### Fixtures
|Fixture|內容|建立方式|最早可用|
|---|---|---|---|
|青櫃|u1 占 A、2 件、原截止 30、延長 0 次、HELD，B 空|空站時 q 用 Key aa 建單 {"box":"A","units":2}，保存回應 h，取快照|US1 BE-01 後|
|延長櫃|同青櫃，截止 45，延長 1 次|青櫃 t=5 以 q 用 Key ex 延長|US2 BE 延長成功案例之後|
|已領|原青櫃於 t=5 由原會員領回，A 空|青櫃 t=5 以 q 用 Key tk 領回 {"box":"A"}|US3 BE 領回成功案例之後|
## 測試案例
'''
rows=[];nums={};refs={};story=0
def section(i,name):
 global story
 story=i;rows.append('### US%d %s\n'%(i,name))
def add(name,api,pre,inp,out,red,ref,inv=None,obs=None,kind='BE'):
 nums[kind]=nums.get(kind,0)+1;cid=kind+'-%02d'%nums[kind]
 for k in ref.split():refs.setdefault(k,[]).append(cid)
 seam=api if kind=='FE' or 'D1' in api else api+'、D1'
 obs=obs or '以操作前 Station.snapshot() 為基線。保留每個 HTTP 回應；回應後先取 Station.snapshot()，再進行下一步。比對 holds、boxes、receipts、ledger 及其相互指向的識別值。'
 inv=inv or '本次操作以外的寄存完整欄位、另一櫃映射、原有流水的內容與次序、先前成功鍵及原始收據逐欄與基線相同，既有會員歸屬不可改寫。'
 rows.append(f'''#### {cid} {name}

- **類型**：{'Acceptance Journey' if kind=='AJ' else 'TDD Slice'}
- **介面／seam**：{seam}
- **意圖**：防止{name}的公開結果與業務契約不一致。
- **前置條件**：{pre}。本例自環境初始狀態獨立建立，目標輸入前確認指定寄存狀態及使用者資格。
- **輸入**：{inp}。
- **觀測通道**：{obs}
- **預期輸出**：{out}。
- **必須不變**：{inv}
- **預期 Red**：{red}。
- **需求依據**：{'、'.join(ref.split())}

''')
 return cid
def reject(name,api,pre,inp,code,ref):
 add(name,api,pre,inp,code+'，回應物件只含指定 error，所有原有成功收據仍能在快照按原會員與鍵定位。此次請求不建立新收據、不新增命令流水、不修改櫃位', '預期 '+code+' 卻出現成功回應，或錯誤回應另帶寄存資料',ref+' NFR-001','除同時合法發生的獨立整理以外，操作前的完整公開快照逐欄相同。包括原件數、原會員、建單時間、截止、延長次數、原櫃與其他櫃、歷史收據及流水次序。')
def ui_case(name,pre,inp,out,red,ref):
 add(name,'U1',pre,inp,out,red,ref,'既有頁面的會員身分不變，畫面全程不出現 Bearer 或請求鍵值。','記錄每次點擊後發出的 HTTP 路徑、身分及帶入的資料，取得回應後讀取目前畫面全部文字與可操作按鈕，按順序比對。','FE')
section(1,'開始寄存')
add('讀取初始容量','D1','空站','連續兩次讀 Station.snapshot()','兩份結果完全相等，holds、receipts、ledger 皆空，boxes 為 A 與 B 各自 null','讀取空站後其中一櫃出現非空寄存號','FR-001','兩個既有櫃號與其空值不變。','兩次公開快照的完整回傳值。','DB')
def create(title,user,box,units,key,t):
 actor='u1' if user=='q' else 'u2'
 return add(title,'B1','空站',f't={t}，{user} Key {key} 建單 {{"box":"{box}","units":{units}}}',f'201，收據 kind=PUT，at={t}，hold 有新 id，owner={actor}，box={box}，units={units}，created={t}，due={t+30}，extensions=0，state=HELD，領回兩欄為 null。快照只含這筆完整寄存，{box} 指向新 id，對應鍵保存相同回應，唯一流水與收據序號、時間、身分及操作相符','成功後新 id 查無資料，或目標櫃仍是空值','FR-001 FR-003 US1-1','未使用的另一櫃原有空值維持不變。')
create('基本寄存','q','A',2,'aa',0)
create('最少件數','w','B',1,'b1',1)
create('最多件數','q','A',4,'four',5)
create('十二字元鍵上限','q','B',3,'ABCDEFGHIJKL',4)
create('單字元鍵下限','w','A',1,'a',7)
for title,body in [('零件數','{"box":"A","units":0}'),('超額','{"box":"A","units":5}'),('未知櫃','{"box":"C","units":2}'),('缺件數','{"box":"A"}'),('字串件數','{"box":"A","units":"2"}'),('布林件數','{"box":"A","units":true}'),('額外欄位','{"box":"A","units":2,"due":99}')]:
 reject(title,'B1','空站','q Key a1 建單 '+body,'422 INPUT','FR-001 US1-4')
for title,auth,code in [('未登入','無 Bearer，Key aa','401 AUTH'),('無效登入','bad，無 Key','401 AUTH'),('遺漏鍵','q，無 Key','400 KEY'),('過長鍵','q Key abcdefghijklm','400 KEY'),('含符號鍵','q Key a-b','400 KEY')]:
 reject(title,'B1','空站',auth+' 建單 {"box":"A","units":2}',code,'FR-001 US1-4')
for title,who,box,code in [('他人占櫃','w','A','BUSY'),('本人重占','q','A','BUSY'),('同時占兩櫃','q','B','LIMIT')]:
 reject(title,'B1','青櫃',who+' Key bb 建單 {"box":"'+box+'","units":1}','409 '+code,'FR-001 US1-4')
add('遺失回應後重送','B1','空站','q Key aa 建單 {"box":"A","units":2}，丟棄已送出的回應。t=1 重送相同要求','重送 201，會員、原 id、件數、狀態與截止完全吻合首次建立的寄存。全站始終只看到一筆寄存和一筆 PUT 流水','再次扣用另一櫃，或重送回覆不同寄存號','FR-002 US1-2','第一次完成後保存的寄存快照、原始收據、目標櫃與首次流水維持原值。','首次丟棄回應後先取 Station.snapshot()；重送後取得該次回應與第二份快照，核對寄存號與容量。')
add('相同鍵同時建立','B1','空站','q 兩個客戶端使用 Key j1 同時建單 {"box":"B","units":3}','兩回應均 201，完整相同含 seq，寄存 h 的兩份快照內容一致，唯一 PUT 流水及唯一收據對上 h 和 u1，B 指向 h','兩回應寄存號相同，流水卻增加兩筆','FR-002 FR-003 US1-2')
add('不同會員競逐同櫃','B1','空站','q Key p1 建單 A 2 件，w Key p2 建單 A 4 件，兩者並行','恰一個 201，另一個 409 BUSY，只有一筆寄存，A 指向勝者 h，件數、會員、流水及唯一收據均與勝者要求及回應一致','兩者均 201 或失敗會員留下收據','FR-003 US1-3')
reject('重用鍵但變更內容','B1','青櫃','q Key aa 建單 {"box":"B","units":2}','409 CONFLICT','FR-002 US1-4')
add('不同會員同鍵','B1','青櫃','w Key aa 建單 {"box":"B","units":1}','201，B 指向 u2 的新寄存，與 u1 的 h 不同；兩份收據按會員區分，新增一筆 PUT 流水對應新寄存','u2 得到 u1 既有 h 的收據','FR-002 FR-003')
add('修正失敗輸入後再用鍵','B1','空站','q Key a3 先建單 A 5 件，再用同鍵建單 A 4 件','第一次 422 INPUT 且快照未變，第二次 201，A 只占用一次，收據及唯一流水對應修正後件數 4','修正後出現 409 CONFLICT','FR-002 FR-003')
add('開始寄存旅程','B1','空站','1. q Key a1 建單 A 2 件。2. 取公開快照','1. 201，回應含 h、A、2、截止 30。2. A 指向 h，hold 與回應相等，僅一筆對應流水與收據','已成功但讀到空 A','US1-1 SC-001 FR-001',kind='AJ')
ui_case('顯示建單結果','空站，阿青在寄存頁','櫃號選 A、件數填 2，按寄存；回傳 201、h=H1、A、2、30、HELD','一個 POST /holds，畫面顯示 H1、A、2、30、HELD','畫面件數為 1','SC-001 FR-008 NFR-001')
ui_case('建單重試','空站，阿青在寄存頁','選 A、2 件按寄存，回應遺失再按重試；收到成功 H1、A、2、30、HELD','先顯示未確認，重試的 Key、路徑及 body 完全相同，最終顯示原回應內容','重試送出新 Key','FR-008 FR-002 US1-2 NFR-001')
ui_case('建單衝突顯示','空站，阿青在寄存頁','選 A、2 件按寄存，收到 409 BUSY','只顯示 BUSY，沒有成功內容或自動重試','顯示已寄存','FR-008 US1-4 NFR-001')
section(2,'查詢、延長與到期')
for t,on,pre in [(29,'on','青櫃'),(30,'on','青櫃'),(31,'on','青櫃'),(30,'off','青櫃')]:
 sealed=t>=30 and on=='on'
 add(f'整理計算 {t} 分鐘 {on}','B5','青櫃，保持實際站台時間 0 並取基線快照 view',f'Station.runSweep(view,{t},{on})','回傳新快照，'+('h 為 SEALED，追加且僅追加一筆 SEAL，時間為 '+str(t)+'，actor=system，無領回人與領回時間。原櫃仍指向 h，收據及其他欄位不變' if sealed else '與 view 逐欄完全相等，h 仍為 HELD，不增加流水或收據'),'計算結果的 state 不符當下是否到期與整理開關','FR-006 US2-4' if on=='off' else 'FR-006','原站台兩次公開快照內容相同，輸入值與輸出中既有流水、櫃號及會員相同。','公開計算回傳與呼叫前後 Station.snapshot()。')
add('已封存重複整理','B5','青櫃，時間 0 取基線 view','取 Station.runSweep(view,30,on) 的輸出作為第二次 Station.runSweep 的 view，再用 31、on 計算','第二次結果與第一次完全相同，僅保留首筆 SEAL 對應 h，時間仍為 30','第二次再產生一筆 SEAL','FR-006','原始寄存欄位與首次整理增加的流水保持相同。','兩次純計算公開輸出。')
add('手動及背景整理競爭','B5','青櫃，整理開啟，時鐘推至 30','讀基線後執行 Station.sweep() 兩次','第一次返回空集合或只含 h，第二次為空。兩次操作後 h 都是 SEALED，全站僅新增一筆 h 的 system SEAL，at=30，序號唯一，A 仍占用。若基線已封存，兩次集合皆空','手動整理後同一寄存出現兩筆 SEAL','FR-006','h 的 owner、units、created、due、extensions、takenBy 和 takenAt、原櫃號及收據不變。','依序核對首次 Station.snapshot()、兩次回傳集合與各自操作後的完整唯讀快照。')
add('關閉整理的手動呼叫','B5','青櫃，於 t=0 sorting(off) 後到 t=30','執行 Station.sweep()','空集合，h 為 HELD，原櫃仍占用，流水仍只包含原 PUT','關閉下仍新增 SEAL','FR-006 US2-4','操作前後完整快照逐欄相同。','呼叫前及呼叫後的 Station.snapshot() 和操作回傳。')
for t in [0,29]:
 add('有效期限內查詢 '+str(t),'B2','青櫃',f't={t}，q 查詢詳情','200，完整 hold 等於前讀 h，含 u1、A、2 件、created=0、due=30、HELD、延長 0、領回欄位為 null。操作後全站快照不變','錯誤拒絕仍有權限的會員','FR-005 US2-1','原有櫃位、件數、截止與所有收據和流水不變。')
for label,token,code in [('查詢缺少身分','未提供 Bearer','401 AUTH'),('查詢身分失效','bad','401 AUTH'),('查詢非本人','w','403 PRIVATE')]:
 reject(label,'B2','青櫃','t=10，'+token+' 查詢詳情',code,'FR-005 US2-1')
reject('查無寄存','B2','空站','t=0，q GET /holds/noSuch','404 MISSING','FR-005 US2-1')
add('期限當刻詳情','B2','青櫃，整理開啟，從 0 直接推到 t=30，此間未手動整理','q 直接查詢詳情','403 EXPIRED，僅有 error。記錄首讀的寄存狀態及流水，另列背景整理的觀測限制','到期後仍回傳件數','FR-005 FR-006 US2-3 NFR-001','原 h、會員、A 映射、2 件、建單時間、原截止、延長次數、原收據與歷史流水前綴均不變。','目標回應、查詢後立即取得第一份 Station.snapshot()，期間沒有其他前景操作。')
reject('到期後一分鐘查詢','B2','青櫃，t=31 手動整理後確認 SEALED','q 查詢詳情','403 EXPIRED','FR-005 US2-3')
reject('暫停整理到期查詢','B2','青櫃，t=0 關閉整理，到 t=30','q 查詢詳情','403 EXPIRED','FR-005 FR-006 US2-4')
reject('到期時他人查詢','B2','青櫃，t=0 關閉整理，到 t=30','w 查詢詳情','403 PRIVATE','FR-005 US2-1')
for t in [5,0,29]:
 extend=add('延長成功 '+str(t),'B3','青櫃',f't={t}，q Key ex 延長',f'200，kind=EXTEND，at={t}，h 的 due=45、extensions=1、state=HELD。回應 hold 與快照一致，增加唯一 EXTEND 流水與同內容收據，流水 id=h、actor=u1、at={t}、seq 等於回應值','截止由操作時間起算或仍為 30','FR-004 FR-003 US2-2','原 A 仍指向 h，owner、units、created、領回欄位與 aa 原始收據、原 PUT 流水相同，B 空。')
 if t==5:header=header.replace('US2 BE 延長成功案例之後','US2 '+extend+' 後')
for title,pre,inp,code in [('非本人延長','青櫃','t=1 w Key e2 延長','403 PRIVATE'),('再次延長','延長櫃','t=6 q Key e2 延長','409 USED'),('到期延長','青櫃，t=0 關閉整理','t=30 q Key e2 延長','403 EXPIRED'),('封存後延長','青櫃，t=31 手動整理後確認 SEALED','q Key e2 延長','403 EXPIRED'),('延長後再到期','延長櫃，於 t=5 關閉整理','t=45 q Key e2 延長','403 EXPIRED'),('延長使用建單鍵','青櫃','t=1 q Key aa 延長','409 CONFLICT'),('延長無身分','青櫃','t=1 bad Key ex 延長','401 AUTH'),('延長非法欄位','青櫃','q Key ex POST /holds/h/extend，body {"minutes":20}','422 INPUT')]:
 reject(title,'B3',pre,inp,code,'FR-002' if 'CONFLICT' in code else 'FR-004 US2-3' if 'EXPIRED' in code else 'FR-004 US2-2')
for t in [30,44]:
 add('延長後查詢 '+str(t),'B2','延長櫃',f't={t} q 查詢詳情','200，回應等於 h 目前完整狀態，HELD、due=45、extensions=1，原櫃仍占用，無 SEAL','誤用原截止 30 拒絕','FR-004 FR-005 SC-002','前後快照逐欄相同。')
reject('延長截止查詢','B2','延長櫃，於 t=5 關閉整理','t=45 q 查詢詳情','403 EXPIRED','FR-005 SC-002')
add('延長鍵跨期重送','B3','延長櫃，t=45 手動整理至 SEALED','q Key ex 原樣延長','200 及原始完整回應含舊 HELD 與原 seq，當下快照仍為 SEALED，延長次數仍為 1，僅一筆 EXTEND 及一筆 SEAL','被錯誤拒絕為 EXPIRED','FR-002 FR-004','已保存的全部欄位、收據、流水及櫃位與本次輸入前逐欄一致。')
add('兩鍵競爭延長','B3','青櫃','t=10，q 以 Key x1、x2 兩個客戶端並行延長','恰一 200、一 409 USED，截止為 45，延長次數為 1；勝者獨有一筆 EXTEND 流水和一筆新收據，兩者序號相符，失敗者不留收據','兩次回應皆成功','FR-003 FR-004 US2-2')
add('延長旅程','B2、B3','青櫃','1. t=5 q 查詳情。2. q Key ex 延長。3. t=30 q 再查詳情','1. 200，截止 30。2. 200，截止 45，持久化次數 1。3. 200，讀到相同 h 的完整新狀態，與前一回應及當下快照相符','延長成功但第三步仍拒絕','FR-004 SC-002 US2-2',kind='AJ')
for title,who,code in [('他人開啟詳情','阿文','403 PRIVATE'),('詳情到期','阿青','403 EXPIRED'),('詳情代號不存在','阿青','404 MISSING')]:
 ui_case(title,'空站，'+who+'在詳情頁，原畫面顯示另一筆 H0、B、1 件、截止 50、HELD','輸入 H1 按查詢，收到 '+code,'發出 GET /holds/H1，顯示 '+code.split()[-1]+'，清空舊寄存資訊，不出現新的寄存資料','畫面仍出現 H0','FR-008 NFR-001')
ui_case('延長畫面','空站，阿青詳情頁有 H1、A、2、30、HELD','按延長，收到成功回應，截止 45','一次 POST /holds/H1/extend，畫面改為 H1、A、2、45、HELD','仍顯示 30','FR-008 US2-2 NFR-001')
section(3,'領回')
add('準時領回','B4','青櫃','t=5，q Key tk 領回 {"box":"A"}','200，kind=TAKE，at=5，hold 原 id=h，狀態 TAKEN、takenBy=u1、takenAt=5；A 為 null，快照與回應一致，僅新增一筆對應 TAKE 流水及一筆收據，seq 與回應相同','領回後 A 仍指向 h','FR-007 FR-003 US3-1','會員、櫃號、件數、建單時間、期限、延長次數、原流水與原收據均不改，B 空。')
header=header.replace('US3 BE 領回成功案例之後','US3 BE-%02d 後'%nums['BE'])
for t,pre in [(0,'青櫃'),(29,'青櫃'),(44,'延長櫃')]:
 add('可領時點 '+str(t),'B4',pre,f't={t}，q Key t1 領回 {{"box":"A"}}',f'200，h 狀態 TAKEN、takenBy=u1、takenAt={t}；A 空，回應 hold 與已存資料一致，新增一筆 TAKE 與同序號收據','回應 403 或沒有釋放 A','FR-007 US3-1','h 的原會員、件數、截止、延長次數、建單時間及先前收據、流水保持原值。')
for title,pre,token,box,code in [('到期領回','青櫃，關閉整理後到 t=30','q','A','403 EXPIRED'),('封存後領回','青櫃，t=31 手動整理到 SEALED','q','A','403 EXPIRED'),('延長到期領回','延長櫃，關閉整理後到 t=45','q','A','403 EXPIRED'),('錯櫃','青櫃','q','B','409 BOX'),('已領再領','已領','q','A','409 CLOSED'),('他人讀已領','已領','w','A','403 PRIVATE'),('無效櫃值','青櫃','q','C','422 INPUT'),('無授權領回','青櫃','bad','A','401 AUTH')]:
 reject(title,'B4',pre,token+' Key t2 領回 {"box":"'+box+'"}',code,'FR-007 US3-2')
add('他人領回','B4','青櫃','t=10，w Key t2 領回 {"box":"A"}','403 PRIVATE，只有 error，領回欄位仍為 null，A 仍為 h，狀態 HELD','未授權領回成功','FR-007 US3-2 NFR-001','寄存號、會員、櫃號、件數、截止、原成功收據及既有流水內容與順序相同。','讀取 HTTP 回應和目標後第一份 Station.snapshot() 的寄存、櫃位與既有紀錄。')
add('兩鍵同時領回','B4','青櫃','t=8，q 以 Key t1 和 t2 同時送出領回 {"box":"A"}','一個 200 和一個 409 CLOSED。h 為 TAKEN，takenBy=u1、takenAt=8，A 空。兩份回應按各自的客戶端識別','兩個請求都回 200','FR-003 FR-007 US3-3')
add('相同鍵並行領回','B4','青櫃','t=9，q 兩客戶端以 Key t3 並行領回 {"box":"A"}','兩回應都是 200 且原始收據逐欄相同，快照只新增一筆 TAKE 與一份 t3 收據且序號相同，h 標記 TAKEN、領回人 u1、時間 9，A 空','產生兩筆不同 seq 的領回收據','FR-002 FR-003 US3-3')
add('重新配置櫃位後重送','B4、B1','已領，t=6 w Key bb 建單 A 1 件，保留新 id h2','t=7，q Key tk 領回 {"box":"A"}，目標仍是 h','回傳第一次 200 和完全相同收據；原 h 仍為 TAKEN，A 仍屬 h2，快照完全相同','舊命令重播釋放了新使用者的櫃','FR-002 FR-007 US3-3','h2 完整資料、A 映射與全部先前收據及流水不變。')
add('領回與延期重疊','B3、B4','青櫃','t=6，q 同時以 Key x 延長、Key t 領回 {"box":"A"}','領回 200、A 空、TAKEN。只接受先延長成功再領回時截止 45、次數 1、流水 EXTEND 後 TAKE，或先領回再延長 409 CLOSED、截止 30、次數 0、只新增 TAKE。每次成功的流水及收據按實際操作一一吻合','兩個命令成功但領回收據仍顯示原截止','FR-003 FR-004 FR-007')
reject('領回後詳情','B2','已領','q 查詢詳情','409 CLOSED','FR-005 FR-007')
reject('已領後延長','B3','已領','q Key new1 延長','409 CLOSED','FR-004 FR-007')
add('領回旅程','B4、B1','青櫃','1. t=5，q Key tk 領回 {"box":"A"}。2. t=6，w Key bb 建單 A 1 件','1. 200，h 已由 u1 領回，A 空。2. 201，新寄存屬 u2，A 對應新 id，h 歷史仍在','第二次建單出現 BUSY','FR-007 US3-1 SC-003',kind='AJ')
for code in ('403 PRIVATE','403 EXPIRED','409 BOX','409 CLOSED'):
 ui_case('領回拒絕 '+code,'空站，阿青在領回頁，先前成功區仍有 H0、B、1 件、TAKEN','輸入 H1 和 A 按領回，收到 '+code,'發出 POST /holds/H1/take，顯示 '+code.split()[-1]+'，清空 H0 和所有既有成功資訊，無重送','仍顯示已領回','FR-008 US3-4 NFR-001')
ui_case('領回遺失後重試','空站，阿青在領回頁','輸入 H1、A 按領回，第一次回應遺失，再按重試，取得 200、H1、A、2、30、TAKEN','先顯示未確認；第二次請求的路徑、身分、Key、內容相同，顯示 H1、A、2、30、TAKEN','重試的 Key 與原請求不同','FR-008 US3-3 NFR-001')
end='''
## NFR 涵蓋
|NFR|內容|涵蓋方式|案例|理由|
|---|---|---|---|---|
|NFR-001|拒絕只含代碼，畫面不洩漏識別憑證|逐例驗 HTTP 與 UI|參見下表 NFR-001|單次可判|
## 需求涵蓋
|需求|User Story|案例|
|---|---|---|
'''
for k,ids in sorted(refs.items()):
 end+='|'+k+'|'+(k[:3] if k.startswith('US') else '見所列案例所屬故事')+'|'+ '、'.join(ids)+'|\n'
end+='''
後端與資料契約由站台組驗證，畫面組不讀資料庫；顯示只由畫面組驗證，HTTP 測試不能證明畫面內容。
## 風險與未涵蓋
- 桌面 HTTP 回應與後續保存讀值無法單獨證明背景排程實際寫入者；手動整理可證實該入口的效果，純計算只能驗計算規則。
- 並行無法鎖定哪個客戶端先行；不預設其順序。未提供精確故障點能力，無法由成功路徑證明所有當機情形。
'''
draft=header+'\n'.join(rows)+end
if __name__=='__main__':print(nums,len(draft.encode()),len(draft),len(refs))
