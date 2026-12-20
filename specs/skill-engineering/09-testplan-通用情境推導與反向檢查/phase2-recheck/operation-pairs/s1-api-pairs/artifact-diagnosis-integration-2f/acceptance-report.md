# Goal 2F｜第四版、第 09 輪 Phase 2 整合驗收

**離線驗收通過。正式 E0／E1 暫不放行。** 依 [2E 契約](../artifact-diagnosis-readiness-2e/contract.md)保留控制器安全門檻。後續回合真實模型自行修正錯名仍未驗證，僅列觀察。剩餘放行風險為用量、正式凍結及執行環境。沒有更改研究設計、原分母或停止線。

## 判定

|項目|狀態|核對證據及限制|
|---|---|---|
|G1 機械與回歸|沿用符合|[2C 64/64、12/12](../artifact-diagnosis-controller-recovery/acceptance-report.md)及[本次完整性檢查](evidence/verified.json)。未重跑舊驗收。|
|G2 後續回合控制器|沿用符合|[S3](../artifact-diagnosis-controller-recovery/mechanical/sim02/S3/result.json)、[S4](../artifact-diagnosis-controller-recovery/mechanical/sim02/S4/result.json) 兩案模擬。|
|G3 真實首回合恢復|沿用符合|[S2](../artifact-diagnosis-controller-recovery/live/S2/result.json)、[S5](../artifact-diagnosis-controller-recovery/live/S5/result.json)。S5 的兩次拒絕共用一次成功。|
|G4 正常、越權|沿用符合|[S1](../artifact-diagnosis-controller-recovery/live/S1/result.json)、[S6](../artifact-diagnosis-controller-recovery/live/S6/result.json)。S6 用量例外不適用新批次。|
|G5 正式路徑|整合及離線通過，待正式凍結|[共用入口](entry.py)、[載入與指紋](bridge.py)及[離線凍結](offline-freeze.json)。直接引用 2C 之 perform、Client.turn、Workspace.call、classify、dispatch、Vault 與 closed。原 2B judge 以獨立模組載入，meter 使用 2C closed。評分器及外層另核 read_pages 逐頁原文。正式啟動分支未執行。|
|G6 唯一變數|靜態與離線通過|[清冊與提示摘要](evidence/verified.json)。正式 21 檔加原稿共 40 頁逐檔逐頁符合。相同票號、記憶碼及暫稿下首回合 UTF-8 偏移 624，移除核准句 87 bytes 後完全相同。後兩回合相同。另用獨立合成 22 檔、40 頁驗證全讀。|
|G7 自然拒絕|離線通過|[逐事件核對](observation.py)、[彙總](evidence/final/simulation/natural.json)、[逐位置明細](evidence/final/passed.json)。5 位置共 6 次腳本拒絕，4 個不同成功更正 ID。涵蓋先查暫稿、連續拒絕、未修正、零機會。無機會時 corrections 為 null。未取得真實後續回合恢復率。|
|G8 批次完整性|離線通過，正式就緒待確認|[五鎖及原分母](evidence/final/simulation/revealed.json)、[負向紀錄](evidence/fault/cases.jsonl)、[時間與預算](cost.md)。60 個合成識別、五階段各十件、並行峰值 2。G 待決、M 缺件留位。隔離設定模擬，正式服務、身分及真實耗時未測。|

## 驗收邊界與稽核

依[事前驗收鍵](acceptance-plan.md)進行。[離線驅動](offline.py)替換 Client 的進入、退出及傳送，阻擋子程序。共用 execute、正式評分器、事件接收、狀態、用量、鎖存與合併程式。受測稿、工具事件、用量、匿名映射、評分碼與引用均由獨立合成資料產生。模型呼叫為零。合成評分只驗證傳輸、引用及統計，無法驗證語意正確性。合成揭組只限本輪合成資料。未讀 2B 未揭組分組及配對，未產生正式配置或位置。

[負向驗收](evidence/fault/passed.json) 25/25 符合預定原因，包括未讀完、越權、歧義、拒絕狀態漂移、雜湊漂移、機密投影、額外介入、缺欄引用、頁面雜湊、預算、提前揭組及未核准設定。其餘斷言未另加分母。[已派送案例](evidence/fault/stop/settlement.json)保留同波已知 101 個模擬 tokens，失敗工作用量未知。未啟動下一波。[未派送案例](evidence/fault/cold/settlement.json)另記未派送。外層派送點在進入工作函式前，不能硬切已在途請求。限時以程式設定及截止檢查驗證，未實等 900 或 1,800 秒。

[首次開發失敗](evidence/dev01.log)因外層把含時間戳的整筆提示紀錄與三個欄位比較，觸發 render。[停止證據](evidence/dev01/simulation/STOP.json)保留。改為逐欄核對索引、提示及工具雜湊。[開發檢查](evidence/dev02/passed.json)與[初版負向測試](evidence/neg01/passed.json)、[修正後負向測試](evidence/neg02/passed.json)各自獨立，未混入最終結果。所有開發及驗收均為離線腳本。

Advisor 兩次唯讀審查。採納獨立載入、放行下一回合前查驗、未送與在途分列的建議。第二次指出 inspect_part 不應計入 read_page 覆蓋、引用須逐欄核必要文件、預算失效須在同鎖停批。均在 2F 外層處理並補測。另記含關閉耗時與已閉合逾時。Advisor 未執行測試或核准正式投放。

[歷史完整性](evidence/verified.json)確認第四版 305、2C 3,410、2D 59 檔未變。2C 維持 4/6，指定恢復 2/4。[2D](../artifact-diagnosis-controller-recovery-2d/acceptance-report.md)維持 0/2。未重投、重評、回填或追認原驗收。

## 放行前

1. 先決定能否接受[預算風險](cost.md)。預留 197,414,730，距停止線 2,585,270。額外兩次往返每份各 13 萬就超限。建議先獨立複核後續上下文的成本，若預估不足即停，不縮減分母。
2. 另案核准後再核 CLI 版本、服務、模型、隔離及本機載入來源。核對正式設定、材料、程式、成本及契約雜湊。當前只有離線凍結，未建立 approved.json。正式入口拒絕缺少授權設定或摘要不符。
3. 正式啟動須另行核准。2B 保持停止。符合所有條件前不得投放、揭組或轉往 H6、Phase 3。
