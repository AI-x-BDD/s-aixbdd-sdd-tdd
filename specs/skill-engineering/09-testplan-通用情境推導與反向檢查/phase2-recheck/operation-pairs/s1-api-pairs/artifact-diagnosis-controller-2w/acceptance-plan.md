## 使用者原始核准提示詞

確認 Goal 2V 根因分析，採用方案 A。

核准執行 Goal 2W 診斷控制器施工及離線驗收。

維持第四版、第 09 輪 Phase 2，保留全部歷史證據、首次結果、原分母及 Goal 2J、2R、2U 停批狀態。

建立獨立新版控制器，改善 RPC 錯誤資訊安全保存、錯誤分類、速率限制摘要、重複用量通知辨識、逐回合成本及分項用量統計。

維持首次錯誤立即停批，不允許控制器或上游自行重試，不重新建立工作階段，不修改業務驗收鍵、材料、預算、時限或研究門檻。

依 Goal 2V 提案執行 V01–V12 離線驗收，使用獨立合成事件，不發送真實模型請求。

驗證敏感資訊遮蔽、未知錯誤、willRetry 真／假／未知、用量重複及倒退、未閉合、診斷寫入失敗、停止傳播與禁止額外請求。

重新驗證受影響的 2C、2M、2H、2T 歷史驗收條件，建立新版凍結、程式差異及驗收報告。

依專案規則諮詢 Advisor。若需調整原研究設計、停止條件或驗收門檻，先停止並回報。

本輪只核准施工與離線驗收，不啟動受測或評分模型、不補投、不重投、不重評、不回填、不讀取未揭組資料。

不得恢復 Goal 2J、2R、2U，不啟動正式 E0／E1、H6 或 Phase 3。真實模型投放須另行核准。

## 交接狀態

原對話只做交接，尚未開始 2W。新對話在繼承的 wsa-tdd 根目錄執行。先讀 AGENTS.md，保留未提交修改，不讀 .spec-kit。只在新 2W 目錄施工，勿覆寫舊證據。避免遞迴讀取含 formal 的歷史目錄、assignment、配對、分組或未揭組內容。舊紀錄只查已列白名單。使用 python3 -B 避免在舊來源建立快取。繁體中文，主代理諮詢唯讀 Advisor 並等回覆後決策。不要把啟動用的提示詞再當交接任務。

## 證據與程式索引

以下路徑均相對於 specs/skill-engineering/09-testplan-通用情境推導與反向檢查/phase2-recheck/operation-pairs/s1-api-pairs/。

- artifact-diagnosis-live-2u/ 的 acceptance-report.md、plan.md、run.py、partial.json、settlement.json、STOP.json、live/T1/rpc/public.jsonl 第 166–175 行、usage.jsonl 第 27–28 行。manifest.json SHA-256 bb8983e6365668169fe243b8a21360df01d8df9dacc9195133b3cb8aa85bf0e0。不得執行原投放入口。
- artifact-diagnosis-batch-2m/ 為 2U 八工具基底。讀 controller/rpc.py、controller/evidence.py、controller/verify.py、observation.py、bridge.py、offline_gate.py、acceptance-plan.md、acceptance-report.md 及相關合成測試。新版本核對實際載入路徑及新指紋，避免跑到舊版或依賴舊啟動入口。
- artifact-diagnosis-controller-recovery/tests/ 為 2C。artifact-diagnosis-integration-2h/ 僅查頂層 ledger.py、startup.py、negatives.py、stress.py 及驗收報告，不讀 formal。artifact-diagnosis-independent-2t/ 查 gate.py、gate_tests.py、protocol.md、acceptance-report.md。舊 2C 機械 64、回歸 12；2M 批次 95 含等效 41；2H 負向 25 與壓力 37；2T 單臂 41、材料負向 90，依影響範圍逐項列證據。只用獨立合成資料，勿重評舊交付。
- 官方協定可參考 https://learn.chatgpt.com/docs/app-server 。不假設 0.179.0 必定提供所有欄位。

## Goal 2V 只在原對話提出的設計與驗收鍵

2U 唯一可確認的停止原因是 App Server error 通知，rpc.py 的投影捨棄細節。上游故障、額度、限流與網路原因均未知。不得由相鄰 rateLimits 通知或重複用量推定根因。舊回合未閉合，末次觀察不能作結算。2V 已諮詢 Advisor；2W 仍須另行諮詢。

方案 A 要求建立獨立診斷版。分開處理非同步 error、同步 RPC error、失敗的 turn/completed 和本機逾時、斷線。用白名單保存安全分類、有效 HTTP 狀態、明示 willRetry 三態、身分相符性、事件序列及限制使用率、重設資訊。未知值保留未知。不要保存或打印原始錯誤、additionalDetails、自由文字、stderr、私密推理、帳號、憑證、環境值或其他敏感內容。ask、__exit__、內外層 STOP、例外與測試輸出皆檢查。即使 willRetry=true 也立即停批，不等待恢復，不重送、不重建。上游未可觀察行為不可聲稱已驗證。若需要改變停止語意，先停下。

用量保留原始通知數，另列相同累計與完全重複數，不能把 last 相加。輸入、輸出、快取、推理各用可信回合末累計差。快取及推理不重複計費。核對型別、範圍、合計、各分項單調、時序及 thread/turn。重複舊通知本身不能證明最後新操作已結算。區分未送出、已閉合、部分可信下限、最後觀察與未知尾端。2U 同型合成案例最後兩筆相同，末筆總量 1,249,896、輸出 753，逐筆相加會多算 89,504 及 27。不得改寫舊資料。

- V01 已知及未知錯誤分類
- V02 缺欄、型別及非法狀態碼
- V03 額度、限流及認證失敗
- V04 429、5xx、網路中斷及本機逾時
- V05 willRetry 真、假、未知
- V06 重複通知及相同累計
- V07 累計倒退、分項異常及跨身分
- V08 工具未閉合、失敗回合及未知尾端
- V09 敏感資訊遮蔽及診斷寫入失敗
- V10 停止傳播、禁止重入及禁止額外請求
- V11 正常交付、版本與回執回歸
- V12 獨立模擬 2U 同類時序，勿重播原始請求

全部必要案例均須通過，事前凍結，保留開發失敗。用離線傳輸與合成事件驗證停止後零新增請求，勿呼叫真實服務或啟動實驗。結案列出檔案、已通過檢查、差異、風險及未驗證項目。


## 事前界線
V01–V12 全通過才接受。停批以實際離線傳輸計數、首次停止鎖及無後續派送判定。成本以 token 計。缺推理分項標未知。使用 2M 合成測試版重跑 2C 64、12、六位置及中斷，2M 95（含 41）、2H 25、37。以本地合成頁面與回執替身隔離未列白名單的舊依賴。2T 重跑 41 中預算與單臂事件、門檻 29 項，改用合成欄位摘要。排除與 RPC 無關的材料 12、90，不讀候選或評分資料。開發試跑與凍結版分開。程式及預期凍結後才執行正式離線驗收。
