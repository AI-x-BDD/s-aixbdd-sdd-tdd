# Goal 2I｜第四版、第 09 輪 Phase 2 正式設定凍結

**建議有條件投放，尚未授權啟動。** 使用者須接受自然恢復仍未知、中途停批及已派送回合可能超線的風險。若要求絕不超過 2 億，建議暫停。此次只執行靜態核對與服務清單查詢。

## 凍結與預檢

[正式設定](../artifact-diagnosis-integration-2h/approved.json)及[封存副本](config.json)逐位元組一致。[外部 SHA-256](seal.json) 為 `6ec02553e8af77240446a7f38930f53414f2c608c51fe2405ffc8c89a5083a92`。以 2H [verify_config](../artifact-diagnosis-integration-2h/entry.py) 在放置前後核對。設定與摘要足以供入口初始化，程式沒有第二道人工作業授權檢查。正式啟動需另行取得使用者指示。

[即時預檢](preflight.json)於台北時間 2026-12-19 08:08:13 完成。使用 [2H service](../artifact-diagnosis-integration-2h/startup.py) 查 CLI 與 App Server 0.179.0、認證有效及 gpt-6.2-sol 在清單內。未建立模型工作階段。medium、無回退、空環境、唯讀禁網、無記憶、隔離動態工具及無專案指令依[原程式](../artifact-diagnosis-controller-recovery/controller/rpc.py)核對。端到端回應、實際配額與持續可用性尚未驗證。

## G1–G8

|條件|凍結時判定與依據|
|---|---|
|G1|符合。[2C](../artifact-diagnosis-controller-recovery/acceptance-report.md) 64 筆機械結果及 12 筆回歸完成紀錄，雜湊吻合。|
|G2|符合。[第二回合](../artifact-diagnosis-controller-recovery/mechanical/sim02/S3/result.json)及[第三回合](../artifact-diagnosis-controller-recovery/mechanical/sim02/S4/result.json)合成拒絕與後續合法操作 2/2。|
|G3|符合。2C 的 S2、S5 首回合真實恢復，S5 共用一次成功。|
|G4|符合。S1 正常、S6 指定 outside_input 停止。正式批次用量未知即停。|
|G5|設定核對通過。[設定](config.json)含九份 2H 直屬程式、2C 控制器、2B 評分器、成本與材料指紋。未呼叫正式啟動函式。|
|G6|符合。[轉譯及渲染核對](audit.json)逐檔逐頁 22 檔 40 頁。原提示及轉譯結果只差核准句，舊第二行是 Shell 交付協定。相同動態欄位下首回合 UTF-8 偏移 624、插入 87 bytes，後兩回合雜湊相同。|
|G7|符合觀察契約。[離線紀錄](../artifact-diagnosis-integration-2h/evidence/final/simulation/batch/natural.json)只驗分類。無機會不算成功，未恢復但證據完整依原業務鍵留位，未閉合即停。後續回合真實恢復仍未驗證。|
|G8|符合投放前條件。[2H 離線驗收](../artifact-diagnosis-integration-2h/acceptance-report.md) 29 次回合檢查、50 件計價、25 項回歸及 37 項壓力檢查。兩組各五份，每份三回合共 900 秒，R/F/D/T/K 各十件、兩路、每階段含鎖存 1,800 秒。正式身分、隔離、計頁、各鎖及五鎖後揭組須在執行時核實。|

## 成本與停止

[估算與假設](../artifact-diagnosis-integration-2h/cost.md)每份三回合 3,315,692、4,680,000、2,340,000，另保留 614,671。每份底線 10,950,363。評分下限 87,911,100。合計 197,414,730，餘 2,585,270，時間估計約 3 小時 29 分。預估已高於警戒值，實際累計達 1.5 億警戒。每回合置換在途值。評分前依匿名頁數相對 24、24、18、25、31 頁的平方倍率逐件向上取整，原價為下限。所有評分各多一頁且受測實耗等於底線時，預估 204,545,700，應在評分前停止。

[成本及停批程式](../artifact-diagnosis-integration-2h/ledger.py)於預估超過 2 億、實際達 2 億或用量未知時阻止新增工作。單次在途無硬上限。遵守 [2E 契約](../artifact-diagnosis-readiness-2e/contract.md)全部停止條件；證據、服務、版本、隔離或設計異常即停。禁止重投、補抽、代答、回填、重評及提前揭組。

## 證據界線

[歷史核對](audit.json)記錄凍結前狀態。第四版 305、2C 3,410、2D 59、2E 兩份文件、2F 2,460、2H 2,811 個歷史檔案核對通過。2H 原清單保持原樣，目錄只新增 approved.json，由 2I 另外封存。2C 4/6、恢復情境 2/4，2D 0/2，保留歷史首次結果。未讀舊批次未揭組資料，無正式位置、配置、分組、配對或初始化鎖。

Advisor 唯讀複核契約與入口，建議區分設定核准與實際啟動，並獨立封存新增檔。主代理採納並另核原件、轉譯與服務。下次啟動前須以外部摘要驗證設定及 2I 證據，核對 2H 原件與唯一新增檔，確認未曾啟動。任何漂移或預算不足先停止。
