# Goal 2E｜正式實驗就緒審查

**暫不放行。** 第四版、第 09 輪 Phase 2。依[選項 A 契約](contract.md)，2C 控制器具候選資格。G1–G4 有合格歷史證據，G5–G8 尚缺新版正式整合證據。後續回合真實模型自行恢復未驗證，已改列觀察項目。使用者核准的是契約變更，正式啟動需另行核准。

## 逐項判定

|條件|本次核對|尚缺證據與解除方式|
|---|---|---|
|G1 符合|[機械原始紀錄](../artifact-diagnosis-controller-recovery/mechanical/a03/results.jsonl) 12 類 64 筆 passed 全真。[回歸完成清單](../artifact-diagnosis-controller-recovery/regression/b02/passed.json) B01–12 齊全。[初敗](../artifact-diagnosis-controller-recovery/failures.md)保留。|限凍結版本。回歸依完成清單及[斷言後寫入流程](../artifact-diagnosis-controller-recovery/tests/regress.py#L92)核對，未重跑。|
|G2 符合|[S3](../artifact-diagnosis-controller-recovery/mechanical/sim02/S3/result.json) 與 [S4](../artifact-diagnosis-controller-recovery/mechanical/sim02/S4/result.json) 各一次拒絕及新 ID 成功。|[模擬器](../artifact-diagnosis-controller-recovery/tests/transport.py)預排更正並模擬用量，僅採認控制器證據。|
|G3 符合|[S2](../artifact-diagnosis-controller-recovery/live/S2/result.json) 一次拒絕，[S5](../artifact-diagnosis-controller-recovery/live/S5/result.json) 兩次拒絕後共用一次成功。|限首回合 read_page，不能外推自然恢復率。|
|G4 符合|[S1](../artifact-diagnosis-controller-recovery/live/S1/result.json) 正常，[S6](../artifact-diagnosis-controller-recovery/live/S6/result.json) 指定越權停止。|不沿用 S6 未知用量例外。|
|G5 未就緒|[2C 路徑稽核](../artifact-diagnosis-controller-recovery/formal-path-audit.md)只涵蓋合成入口。13 個 controller Python 檔符合 2C freeze。[2B 入口](../artifact-diagnosis-e0-e1/batch.py#L27)綁舊模組、舊目錄及[停止紀錄](../artifact-diagnosis-e0-e1/STOP.json)。|需全新入口與實際載入指紋，整合正式資料、拒絕核對、評分及鎖存。不能重啟舊入口。|
|G6 部分符合|[2B 提示](../artifact-diagnosis-e0-e1/instructions.json)首回合 E1 指定句出現一次，UTF-8 偏移 624，長 87 bytes，移除後與 E0 相等。共用兩段後續指令。七個受測工具與 2C S1 宣告相同。|尚無新版正式最終渲染差異、共同設定及材料凍結。按契約使用相同動態欄位逐輪核對。|
|G7 規則已訂，整合待驗|[分類器](../artifact-diagnosis-controller-recovery/controller/classifier.py)只接受唯一相鄰重複變體。[2D 結果](../artifact-diagnosis-controller-recovery-2d/acceptance-report.md)示範零拒絕記不可判定。|[livecheck](../artifact-diagnosis-controller-recovery/livecheck.py#L32)依賴合成 oracle、指定首筆請求及預定次數。正式資料需獨立核對任意時點每次自然拒絕，分列無機會、重試、修正及異常。|
|G8 部分符合|[原協定](../artifact-diagnosis-e0-e1/protocol.md)、[統計](../artifact-diagnosis-controller-recovery/controller/stats.py)、[排程](../artifact-diagnosis-controller-recovery/controller/scheduler.py)及 B05–12 支持原分母、兩路、五鎖及停止設計。|須補新版整合、隔離與預算證據。執行時另核模型、認證、工具、隔離及服務可用性。|

## 正式入口的具體缺口

1. [舊入口](../artifact-diagnosis-e0-e1/batch.py#L47)以五個參數呼叫 package。[2C package](../artifact-diagnosis-controller-recovery/controller/package.py#L2)另需 rubric。[2C judge](../artifact-diagnosis-controller-recovery/controller/judge.py)僅列階段與文件，未包含[原正式評分](../artifact-diagnosis-e0-e1/judge.py)的 JT、grade、parse。需確認兩工具、逐頁引用、首次分數與拒絕核對皆接到新版入口。
2. [轉譯](../artifact-diagnosis-e0-e1/instructions.py)取第一行。核對[原文](../artifact-diagnosis-e0-e1/original.json)第二行為舊 Shell 交付協定。兩組共同改用 submit、回執及回合放行，未見額外組間介入。下一批仍須核最終提示。[正式清冊](../artifact-diagnosis-e0-e1/preflight.json)依[來源映射](../artifact-diagnosis-e0-e1/baseline.py)逐檔逐頁重算，22 檔 40 頁全符。[2B 首決要求](../artifact-diagnosis-e0-e1/trials.py#L44)涵蓋 10 檔 20 頁，[2C](../artifact-diagnosis-controller-recovery/controller/trials.py#L21)要求全讀。[獨立複核](../artifact-diagnosis-controller-recovery/controller/verify.py#L67)預設仍為子集，正式入口需顯式全檔複核。要求頁數改變不能推定實際耗時加倍。
3. 新版需核 10 個受測、50 個評分位置的身分隔離、匿名投影、前鎖依賴及禁止提前揭組。舊入口傳入票號與識別碼，[投影檢查](../artifact-diagnosis-controller-recovery/controller/package.py)禁止「記憶碼」字樣，未見傳入實際記憶碼值。須檢查值本身。尚無洩漏事證。
4. [預算](../artifact-diagnosis-controller-recovery/controller/budget.py)在啟動前及完成後檢查。[排程](../artifact-diagnosis-controller-recovery/controller/scheduler.py#L30)以兩個 worker 分批。新版須證明異常後不再啟動待辦、妥善結算在途或明記未知、保存 STOP 且不揭組。建議另案用離線合成事件核對，不新增受測模型補驗。

## 時間與成本

依[原預留](../artifact-diagnosis-e0-e1/estimate.json)及[2C 敏感度試算](../artifact-diagnosis-controller-recovery/readiness.md)重算。十份受測各 9,910,363，加五階段評分 87,911,100，共 187,014,730 tokens。若每份額外往返兩次，每次 130,000，合計 189,614,730，距停止線 10,385,270。每份十次則為 200,014,730，超出 14,730。預估已高於警戒值，執行警戒按實際累計。單次在途請求無硬上限。

沿用每份約 762 秒情境，距 900 秒約 138 秒。R、F、D、T、K 各約 1,053、879、937、902、1,018 秒，含十份依序受測合計約 3 小時 27 分。這些都是舊情境估計。須以 40 頁要求、實際入口及在途餘裕重新核算。[2D](../artifact-diagnosis-controller-recovery-2d/cost.md)沒有拒絕，不能用來估恢復成本。

## 複核與保存

Advisor 唯讀複核程式，建議暫不放行。採納其入口、提示、隔離與預算檢查，因均能從程式或契約找到對應缺口。Advisor 未逐條審核本契約全文。主代理另核排程迴圈，每次提交兩件，未採用「一次排入全部工作」的說法。

本次核對第四版 305 檔、2C 3,410 檔及 2D 59 檔，全部符合各自清單。[2C](../artifact-diagnosis-controller-recovery/manifest.json) 清單 SHA-256 為 aed7826ff8215a7b853da7f7222adafa2a8b36f7adcf5f5bebf94fbaeddb0375。[2D](../artifact-diagnosis-controller-recovery-2d/manifest.json) 為 ac44099f71135c97d1d374f2048aaf5d4313e3e316254fe1b7ae6cdc1e582b80。2B 僅核公開協定、程式、提示、材料及預估等指定來源，未讀未揭組配對與分組。沒有新增正式位置、模型補驗、重投或重評。維持原結果。下一步僅建議另案核准 G5–G8 整合準備。
