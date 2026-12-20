# Goal 2AC 隔離施工及驗收

第四版、第 09 輪 Phase 2。**整體未通過，禁止投放**。保留 2J、2R、2U 停批。未讀取歷史批次、分組或真實憑證。沒有啟動實驗模型。測試使用固定合成回覆。模型名稱只作為請求欄位。等待另行核准。

## 結論

採用 Advisor 的建議，分開記錄許可、送端及收件。原生設定關閉外掛。隔離 [Rust 修改](adapter.patch) 停用預熱、認證恢復、回退、重新導向和 reqwest 自動重試，於傳輸入口檢查一次性檔案許可。控制器共用停批檔。建置與假服務見 [BUILD.md](BUILD.md) 和 [版本摘要](freeze)。

[最終逐項觀測](evidence/result.json) 及 [22 個修改版案例的局部檢查](evidence/assertions.log) 涵蓋正常、工具與故障。22 列均符合該列的計數與狀態斷言。這不表示 33 個驗收項目通過。每批分母 2，單工作階段案例未派送的第二個編號保留。首次和後續批次分開。判定只適用本機指定組態及觀察期間。沒有供應商端證據。

- [官方版斷線](evidence/control/ws_drop/receipts) 收到 1 次預熱、6 次 create、1 次 HTTP POST。[自建版](evidence/local/ws_drop/receipts) 收到 6 次 create、1 次 POST。[修改版](evidence/final/ws_drop/receipts) 收到 1 次 create。[送端](evidence/final/ws_drop/sender) 完成一次 flush 後停批。
- 三版正常與工具案例都完成。工具參數為空物件，第二次請求帶回合成結果。兩個自建版本都多出 warning，原始警告內容未封存，無法確認原因。請求欄位也有差異。沒有事後排除。
- [補充壓縮測試](evidence/compact_inject_test/ws_compact/receipts) 顯示，額外建立空白 1.follow 就能讓非工具壓縮請求取得傳送資格。此負向測試刻意繞過宿主核發步驟。Rust 僅檢查檔案存在，沒有驗證用途或與實際工具結果的關聯。這是放行阻礙。

## B01–B19

表中通過限列出的合成情境。一般 HTTP 測試用 AC_TRANSPORT=http 固定起始傳輸，無法證明正常 WebSocket 流程會到達該分支。證據路徑相對於 [evidence](evidence/)。每批的 sender、receipts、host、stop、batch/events 分別記錄交付、收件、事件、首錯和控制器時序。

|鍵|判定|實際範圍與證據|
|---|---|---|
|B01|通過|final_http 的 http_429、http_503、http_disconnect 各一次 POST，送端停於 http_status 或 http_transport。|
|B02|通過|final/ws_drop、ws_partial 及 final_http 的 http_stream、http_partial、http_no_end 均無第二次推論。|
|B03|不可判定|連線錯誤已阻斷。未證實原版命中無上限等待分支。|
|B04|不可判定|原版重連可見。未取得首次靜默重試特定條件命中證據。|
|B05|通過|control 與 local 的 ws_drop 都回退到 HTTP，final/ws_drop 停在 ws_stream，未交付 HTTP。|
|B06|通過|control/426 與 local/426 均有 POST。final/426 只收 1 次握手，upgrade 停批。|
|B07|不可判定|final_extra/ws_limit 命中連線上限，僅一次 create。未單獨觸發閒置連線失效重建。|
|B08|通過|macOS 版 schedule_startup_prewarm、preconnect_websocket、prewarm_websocket 提早返回。control/ws_drop 有 warmup，final 無預熱交付。|
|B09|通過|上述三個預熱入口在本組態不啟動預熱，因此不產生預熱失敗回退。未宣稱其他平台不可達。|
|B10|通過|final_http/http_401 只有一次 POST，http_status 停批先於上層認證恢復。|
|B11|通過|final/auth_ws 握手 401 和 final_extra/ws_reauth 串流 401 分別停在 upgrade、ws_stream。|
|B12|不可判定|已攔截 handle_unauthorized 與 UnauthorizedRecovery::next。假 API key 未逐一命中供應商恢復、Reload、RefreshToken、ExternalRefresh。|
|B13|通過|[路由](evidence/routed/)與[直接連線](evidence/direct/)各測 307、308。實際 ResponsesClient 送出含合成私有結果的請求，兩端各一次，沒有重發。屬用戶端整合測試。|
|B14|不可判定|307、308 未跟隨。無 TLS 憑證失敗與代理恢復動態證據。|
|B15|不可判定|建構器使用 retry::never()，未注入 HTTP/2 底層重試條件。|
|B16|不可判定|compact_final 拒絕未授權的第二次寫入。未命中本機壓縮的音訊或縮短歷史重試。|
|B17|不可判定|compact_base 在壓縮後重送並達時限。compact_inject_test 以額外許可觸發遠端壓縮 503，ws_stream 停批。模型回退未獨立命中。|
|B18|不可判定|final_extra/ws_overflow 無重送，正常工具回合可續送。其他自動取樣及恢復分支未完整命中。|
|B19|通過|control_extra 與 local_extra 的 ws_owner 更換假登入後再握手，final_extra/ws_owner 記錄 owner_or_reset，僅首次 create。|

## Z01–Z14

|鍵|判定|證據與限制|
|---|---|---|
|Z01|不可判定|已記錄版本、端點和各批計畫。補正鎖檔及關閉外掛各有歷程，沒有涵蓋全部設定的事前凍結證明。|
|Z02|不可判定|[原始鎖檔建置失敗](early/plain.log)。[自建](plain2.log)與[最終修改版](modified2.log)成功。未獨立重建兩次或驗證官方來源。|
|Z03|通過|[隔離規則](local.sb) 由子程序繼承。[探測](probe2.log) 顯示非允許埠被拒。空白環境與假登入，未啟用代理。限此本機組態。|
|Z04|未通過|[逐欄結果](evidence/result.json) 的 ws_ok、ws_tool 均有事件數、訊息 ID、建立時間及 client_metadata 差異。工具順序、用量與完成一致。|
|Z05|不可判定|B 表仍有缺口。|
|Z06|不可判定|六類有傳輸證據。http_timeout 由宿主 8 秒截止終止，無法判斷用戶端內部逾時。|
|Z07|不可判定|TLS、HTTP/2、代理及部分認證流程未命中。|
|Z08|不可判定|[局部檢查](evidence/assertions.log) 無停批後新增交付。[Direct 預停](evidence/prestop/) 拒絕兩次。底層協定及佇列仍有缺口。|
|Z09|不可判定|[控制器拒絕](evidence/final/ws_drop/host_check) 同編號和下一編號，未驗證跨宿主重啟。|
|Z10|未通過|[正常工具](evidence/final/ws_tool/host) 和失敗工具受控，但 [額外許可](compact_inject.py) 可以跨用途使用，見上文。|
|Z11|通過|[雙程序](evidence/concurrent/) 兩筆 POST 在首錯前交付。一次 stop、一次 notice。另一程序晚到完成，控制器記為 late，沒有再送。限本次時序。|
|Z12|不可判定|有獨立送收紀錄。控制器即時核對的是許可，網路收件在事後核對。未證明收件遺失時能即時停批。|
|Z13|不可判定|[首次片段](evidence/final/ws_partial/host) 留 9 位元組長度與摘要。已封存安全欄位。未完成所有儲存中斷及原始暫存資料清理驗證。|
|Z14|不可判定|共用內建 openai 與 App Server。假端點、強制 HTTP、停用外掛及預熱影響可達性。未證實與預定實際路徑完全一致。|

## 首次證據與後續決策

[首次基線](early/summary.json) 的 normal 收到 426，503 與斷線達時限。[補充案例](addendum/extras.log) 首次變更假登入後，假服務重連又發同一工具，斷言失敗。修正服務後另建 owner2。首次修改版 [patched](trials/patched/) 在 WebSocket 前停於 http_denied。repeat 因埠仍由前次服務佔用而未啟動，repeat2 同樣拒絕。依 Advisor 建議保留拒絕與停批。只將 plugins 設為 false 後，[diag3](trials/diag3/) 和 native 正常完成。這支持背景請求干擾的推論，沒有確認原始網址。另補 Direct 入口並重建 modified2。所有正式對照使用同一設定。未改動 2AB。

建議後續先核准工具資格與實際請求綁定的修正，再補三版事件差異及缺漏分支。保留停批。暫存隔離目錄含建置快取與合成工作階段，約 16 GB，未刪除。
