# 第 09 輪 Phase 2｜整合驗收

**通過。** 只有合成樣本進入本次驗收，正式實驗另立新位置。依據 [驗收紀錄](acceptance.json) 與 [合成總表](acceptance/a02/pipeline/pairs.md)。

|條件|實際結果與證據|
|---|---|
|A 歷史完整性|首次中止 22、控制器 v2 67、歷史 D 309、五鎖 143 個樣本檔、第四版 305、21 份專案檔與 03 原稿均符合。HEAD 未變，保留工作目錄原 13 筆狀態。|
|B 邊界|[歷史原事件索引](acceptance/a01/offline.json) 254 筆，T 223 筆。排除後段 32、前段 145、跨界 2，兩筆 item_52 亦排除。44 筆含 10 次讀取、10 次查閱、22 次編輯或嘗試、2 次探查。24 則公開訊息全部核對與排除。未重播或另製歷史材料。|
|C 正常流程|[a02](acceptance/a02/pipeline/collected.json) 兩個新 CLI 工作階段各三次交付、兩次完整讀取、9 筆命令。使用正式 collect、actor、execute、projection 路徑。交付、原始檔案及指示雜湊通過。|
|D 五階段|[a02 五鎖](acceptance/a02/pipeline/revealed.json) 各自匿名映射、會話互異。正式 grader、parse、check_chain、reveal 路徑，合成紅藍資料正確計為 01。另用[五次真實權限探針](acceptance/a01/readers02/passed.json)確認唯讀、不可讀同層其他測試目錄。未向評分者提供實驗原件或鍵。|
|E 異常|[14 種異常](acceptance/a02/faults.json)、[真實錯讀](acceptance/a01/wrong/STOP.json)、[長命令與退出碼 1](acceptance/a01/long/stream.jsonl)、[交接與終稿限制](acceptance/a02/extra.json)符合預期。另驗缺件、重複、格式、竄改材料或分數、提前揭組、重入、逾時。篡改僅對臨時合成副本進行。|
|F 隔離|合成專屬字串分段驗證，交接不入 T/K。原位置、介入、路徑、事件 ID、時間、組別與歷史目錄以遮蔽或拒絕處理。前分及控制資料不在白名單。未證明語意上完全無法推測介入。|
|G 放行|[機械檢查](accept.py) 已通過，正式批次重新核對輸入、工具及清單後才可凍結。|

## 首次失敗與修正
- [a01 第二個合成位置](acceptance/a01/pipeline/samples/nb6196f1a15f55e/STOP.json) 在交付終稿後又開始命令，第 41 筆遭拒。未留原命令，不能判定其用途。保留原件。新版只接受受限的終稿後唯讀查驗並整筆排除，其他命令仍拒絕。再用全新 a02 兩個位置完成流程。合成指示明訂交付後不再下命令，正式提示未變。
- [首次權限探針](acceptance/a01/readers/first-failure.txt) 使用舊版子目錄，啟動前找不到檔案。更正探針路徑後新建五次獨立測試，全部通過。
- Advisor 建議明確區分已閉合與未閉合的逾時事件，鎖存材料和前鎖。已採納，以保留必要首次證據。未知事件與未閉合的逾時仍須停批。
