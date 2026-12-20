# Goal 2AB 通用盲測框架

第四版、第 09 輪 Phase 2。離線驗收完成。實際適配器尚未驗證，禁止投放。2J、2R、2U 維持停批。此目錄不讀取或恢復歷史工作。

## 執行與範圍

在 macOS 從專案根目錄執行 `sh scripts/goal2ab/offline.sh synthetic01`。每次使用新名稱。入口清空環境、停用個人 Python 設定，以 sandbox-exec 拒絕網路。只提供記憶體服務、假憑證與合成資料。命令成功只代表離線測試通過。

- [controller.py](controller.py) 的 Batch 每批獨占新目錄。工作階段編號限原分母內。每個編號只派送一次。計畫固定唯一變因、隔離方式與工具順序。工作階段各有獨立上下文。
- Adapter.enter 只能立即交付，不得等待遠端。控制器在同一把鎖內消耗一次性物件、落盤、交付。工具結果須交還該回合的原物件。首錯清空資格，寫入 stop 後才通知。通知只能做非阻塞工作。傳送例外視為送達不明。舊目錄一律拒絕開啟。
- 送端 sent 與收端 receipts 各自記錄工作階段、種類、回合。同步核對要求兩端立即可觀測。真實非同步適配器須另證明收件確認與停批時序。缺證據須停批。外部繞送可由核對發現，控制器無法攔截未接管的路徑。
- 首次結果記錄完成或故障分類。合成正常回覆見 trace.json。部分回覆只留長度及摘要。原始錯誤、憑證與私密推理不進日誌。適配器須預先固定安全分類。每批 events 有雜湊鏈及 head。manifest.json 覆蓋該次其他檔案。這可檢出意外變動，無法防止有寫權者重算全部摘要。
- [gate.py](gate.py) 分層判定。每鍵需提交完整觀測清單，明確失敗優先，空白或未知為不可判定。兩層全部通過才具備技術資格。沒有投放功能。

## 驗收證據

[第一次正式核對](evidence/verified1/report.json)與[第二次正式核對](evidence/verified2/report.json)各 14 項測試通過。下表路徑相對於 [verified1](evidence/verified1/)。兩次都使用新合成批次。每種故障獨立注入。全部實際適配器項目均無證據。

|鍵|框架已通過的範圍與證據|實際適配器不可判定的範圍|
|---|---|---|
|Z01|freeze.json、freeze/events，拒絕變更分母及重開|核准環境、實際設定與版本凍結|
|Z02|build.json，獨立程序編譯位元組一致|原版、自建與修改版來源、工具鏈及可重建性|
|Z03|network/events，封鎖本機綁定，隔離失效停批|實際子程序、代理及憑證隔離|
|Z04|trace.json、drift/events，兩個工作階段逐欄比對固定期望，允許差異為空|三版正常流程等效|
|Z05|各故障目錄的 stop 與測試命中斷言|實際分支命中或不可達證據|
|Z06|429、5xx、401、disconnect、timeout、stream、fallback 各批 events|原七類實際傳送路徑|
|Z07|307、308、426、tls、http2、warmup、auth、partial、no_end 各批 events|協定、認證與適配器擴充分支|
|Z08|每批通知內嘗試重送、重連、回退，兩端無新增事件|底層自動操作|
|Z09|live/events，拒絕重建、新派送及另一工作階段未用資格|宿主重新派送與重建|
|Z10|normal、forged、replay、other，拒絕偽造、重複、跨批及失敗工具結果|真實工具事件與回合綁定|
|Z11|race/events，同步屏障競爭，唯一 stop 與 late|跨程序競爭及晚到回覆|
|Z12|unknown/events 送三收二，missing、lost、bypass 皆停批|兩端獨立可觀測性與實際收件|
|Z13|storage、first、loss、manifest.json，遮蔽、首次片段摘要與證據遺失停批。loss 刻意將 events 改名 preserved|真實資料遮蔽、清理及封存|
|Z14|正常與注入共用 Fake.enter、Service.receive，首請求與兩端路徑一致|假服務與預定真實路徑一致性|

[測試](acceptance.py)只驗證具名合成事件。沒有模擬完整協定棧，不能判斷供應商內部執行次數。握手、預熱及推論分計。合成分母為每批 2，停批後未派送者留在分母內。

## 保留的開發紀錄

首次紅燈為尚無 controller 模組。trial1 通過 8 項。trial2 的送達不明與部分回覆測試失敗，trial3 修正後通過。check1 增加分層報告。[check2](evidence/check2/report.json) 發現欄位可仿造資格，改用物件身分。final1 與 final2 各自同程序通過，但跨程序編譯摘要不一致。[cross1](evidence/cross1/report.json) 以獨立程序重現 Z02 失敗。將無序分類集合改為固定順序後，以 verified1、verified2 重驗。早期紀錄不作放行依據。

## Codex 適配器施工提案（等待核准）

建議下一案只核准隔離施工及假服務驗收。保留舊批次停批，另行核准才可投放。依交接預定 App Server 0.179.0、gpt-6.2-sol、medium、內建 openai。這些是提案輸入，本輪未檢查實機。分支索引沿用 [2AA 指定提交](https://github.com/openai/codex/tree/def35dcf1e9d26e96d542cbe87d9db15d088cb6b/codex-rs)，可達性待查。

1. 凍結作業系統、工具鏈、來源、依賴鎖、端點、傳輸、假登入、代理、隔離與允許差異。只用假身分。比對官方原版、同提交自建原版與研究修改版。正常固定回覆逐欄核對請求、上下文、事件、工具順序及參數、用量、完成與隔離。
2. 逐分支評估原生設定、外部控制及內部修改。優先使用能在實際送出前攔截並留下證據的最小改動。若需修改來源，只在另案授權的隔離副本施工。控制器及傳送入口共用停批狀態，另用假服務記錄接收。不要以重試通知或零接收推論零重送。
3. 按下表逐一建立新合成批次，記錄故障位置、首錯、通知、雙端順序與晚到事件。未命中時需附不可達證據，否則維持不可判定。任何失敗或缺證據均不得放行。

|來源索引|驗收分支|
|---|---|
|codex-client/src/retry.rs、core/src/responses_retry.rs|B01 HTTP 重試、B02 串流重試、B03 無上限連線、B04 WebSocket 首次靜默重試、B05 HTTP 回退|
|core/src/client.rs、core/src/session/startup_prewarm.rs、login/src/auth/manager.rs|B06 升級 426、B07 失效連線重建、B08 預連線與預熱、B09 預熱失敗回退、B10 HTTP 認證恢復、B11 WebSocket 認證恢復、B12 供應商及登入恢復，含 Reload、RefreshToken、ExternalRefresh|
|codex-api/src/endpoint/responses.rs、http-client/src/route_aware_client_pool/execution.rs、Cargo.lock|B13 私有工具結果 307/308、B14 重新導向及 TLS／代理恢復、B15 reqwest 重試|
|core/src/compact.rs、compact_remote_v2.rs、session/turn.rs、client.rs|B16 壓縮重試、B17 遠端壓縮與模型回退、B18 重取樣與恢復、B19 認證擁有者變更|
