# Goal 2M｜控制器差異與工具契約

[完整程式差異](changes.diff)以 2C 的 controller、tests、livecheck 與 2H 的整合程式為基準。新版只供離線驗收。[凍結](freeze.json)綁定程式、合成材料、測試、八項工具、共同提示渲染摘要及成本政策。2I 設定不適用本版本。

## 使用方式

模型可選擇原 replace_once，或一次提供 replace_batch 的起始版本與有序修改陣列。例示目前版本 7，暫稿為「甲乙」。此例為合成資料。

```json
{"version":7,"edits":[{"before":"甲","after":"丙"},{"before":"丁","after":"戊"},{"before":"乙","after":"己"}]}
```

第一項使暫稿變成「丙乙」，版本 8。第二項沒有匹配，第三項不執行。控制器只回傳事實。

```json
{"status":"partial","applied":1,"failedIndex":2,"reason":"match_count","matchCount":0,"currentVersion":8,"notExecuted":[3]}
```

模型依此自行決定是否繼續。後續工具請求使用新的 Call ID，修改時帶版本 8。沒有控制端自動重送、跳過失敗繼續、推薦修改或自動回滾。相同文字若唯一匹配，沿用原行為增加一版，另標 contentChanged=false。成功全部執行時 status=success。第一項不匹配時 status=failed。未執行項逐項記 skipped 與 matchCount=null。

## 程式邊界

|位置|變更及限制|
|---|---|
|[access.py](controller/access.py)|追加獨立陣列 schema。既有入口先驗工作階段、Call ID、版本、長度 1–5、完整欄位、字串型別及非空 before。布林值不可充當整數。鎖內只占用一次 ID。每項以當時全文計算逐字匹配。完整結果更新快照，部分成功也能以目前版本繼續。|
|[custody.py](controller/custody.py)|第三回合由首修原始位元組解碼，保留 CRLF。清冊載入已封存文件同步保留換行。原提交、票號、記憶碼、回執和 replace_once 本體未修改。|
|[trials.py](controller/trials.py)|兩組共同說明批次為可選、逐項版本與餘項未執行。保留工具逐一呼叫與等待結果。|
|[verify.py](controller/verify.py)|依原始 RPC 請求順序，以 count、partition 重演。逐項核對 ID、順序、參數、版本、內容及雜湊，驗證回覆、首次交付和回執。未交付回合也核對操作。|
|[observation.py](observation.py)|另以 split、join 從原始參數重建。核對實際回文、批次事件時間、拒絕前後狀態及封存位元組，保存每位置的批次大小與部分失敗。兩路共同依賴原 RPC 事件來源，重演邏輯互相獨立。|
|[bridge.py](bridge.py)|載入本目錄 controller，檢查模組路徑、原七項與兩項評分宣告及新八項摘要。保留原分類、控制器來源及成本政策核對。|
|[entry.py](entry.py)、[startup.py](startup.py)|獨立離線入口只接受 offline，沒有正式啟動分支。驗收使用合成服務資訊、虛構配置與事件。沒有啟動真實服務。|
|[offline.py](offline.py)、[batch_checks.py](batch_checks.py)、[offline_gate.py](offline_gate.py)|加入批次腳本、逐筆對照及竄改測試。凍結驗收程序拒絕建立子程序、連線及重用完成目錄。livecheck 僅用於原合成傳輸回歸。|

2C 控制器 13 個 Python 檔案中變更 4 個。rpc、classifier、evidence、common、budget、judge、package、scheduler、stats 九個檔及 2H 的 ledger、negatives、stress 保持相同。原 2C 五份 tests 原樣移入新目錄。

## 操作與證據

一筆 request、一至五筆 batch_item 與一筆 result 共用同一真實呼叫識別。每項有 thread、turn、stage、call、itemIndex、args、versionBefore、versionAfter、hashBefore、hashAfter、contentChanged、matchCount、status 及時間。result 另含工具名、版本及回文雜湊。工具回覆與 submit 的正式回執分離。批內沒有模型讀取、交付或變更決策的插入點。

結構錯誤在任何項目修改前中止。只有普通匹配失敗適用成功前綴。寫入或回覆中斷時，已有操作證據不得視為完整回執，必須停止並保留現況。禁止在原位置重新執行。
