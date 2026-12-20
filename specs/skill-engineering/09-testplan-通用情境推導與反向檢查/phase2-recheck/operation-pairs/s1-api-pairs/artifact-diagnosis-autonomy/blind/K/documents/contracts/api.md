# station API v1
所有路徑相對 /v1。以 JSON 物件回覆。以 q、w 分別代稱 u1、u2 有效 Bearer，bad 無效。寫入在 Key 標頭傳入不含空格的英數字串（1 至 12 字元，區分大小寫）。只測本合約操作及指定 JSON 資料。拒絕格式僅 {"error":"代碼"}。判斷順序如下，先命中者優先。
1. 未提供或無效 Bearer：401 AUTH。寫入未提供鍵或格式不符：400 KEY。
2. 寫入鍵已成功使用：按 FR-002 原回應，若改內容為 409 CONFLICT。JSON 欄位順序不影響比較。
3. POST /holds body {"box":"A","units":2}。欄位必填不得額外欄位，櫃號須為字串 A 或 B，件數須為 1 至 4 整數，布林不算，違者 422 INPUT。先查目標櫃已占 409 BUSY，再查會員已有未結寄存 409 LIMIT。成功 201。
4. GET /holds/{id} 無 body、不使用 Key；POST /holds/{id}/extend body {}；POST /holds/{id}/take body {"box":"A"}。寫入先驗 body，不符格式或 box 非 A/B 回 422 INPUT。其後三者依序判定：不存在 404 MISSING、非本人 403 PRIVATE、已領回 409 CLOSED、已到期 403 EXPIRED。延長次數已用回 409 USED。領回櫃不符回 409 BOX。其餘成功 200。
5. GET 成功只回完整寄存紀錄。寫入成功只回 {seq,kind,at,hold}，kind 為 PUT、EXTEND 或 TAKE。hold 為該次提交時完整紀錄。對應流水恰一筆。相同鍵的同一次領回競爭，兩份成功回應完全相等。不同鍵的同一次領回競爭，勝者成功，敗者按已領回判定。若同時競逐同櫃，成功者身分、件數、櫃位、流水、可重播收據必須一致。
