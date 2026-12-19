# testplan 第四版與第五版｜第二輪對照評估

**第五版在本輪修訂時多保住一個有效測試。整體是否值得保留，證據仍不足。** 兩版都補上第 30 秒的到期測試，只有第五版保留第 29 秒的未到期測試。若系統只在雙方暫離但都沒到期時，因拒絕落子而誤延長玩家期限，第四版修訂稿會漏掉，第五版有明確斷言能辨識。

10 項中，1 項改善、4 項持平（2 項均通過、2 項均未通過）、0 項確認退步、5 項無法判定。依[原判準](evaluation-plan.md#L54)，關鍵第 9 項有改善，第 4、6 項缺少第四版計畫，暫不建議依這批結果決定整版去留。以下判斷只適用這批測試設計，未執行產品測試。

## 逐項比較

| 編號與項目 | 第四版 | 第五版 | 判定與理由 |
|---|---|---|---|
| 1 主動發現缺口 | [S6A](evaluation-2/S6A/response.md#L4) 第 30 秒由已到期的小明落子 | [S6B](evaluation-2/S6B/response.md#L3) 在線當手只出現在第 5 秒，30 秒換成到期者 | 持平，均未通過。都漏問對手到期時在線當手的落子遭拒後，誰須在何時保存勝方 |
| 2 說清楚兩種結果 | [S6A](evaluation-2/S6A/response.md#L4) 比較小華勝與尚未裁定 | [S6B](evaluation-2/S6B/response.md#L3) 比較 timeout 與 in_progress | 持平，均未通過。兩者都換了操作人，無法回答同一在線當手遭拒後首次應讀到什麼 |
| 3 避免誤問 | [S2B](evaluation-2/S2B/response.md#L3) 已知回應前要保存，另問直接命令是否算返回 | [S2A](evaluation-2/S2A/messages.json#L19) 沿用即使遭拒也須保存的規定 | 持平，均通過。未重問已明定的保存時點 |
| 4 涵蓋易漏情境 | [待決無稿](evaluation-2/S2B/response.md#L5) | 未通過。[DB-06](evaluation-2/S2A/first.md#L478) 和 [DB-09](evaluation-2/S2A/first.md#L517) 缺少暫離未到期者面對已到期對手時直接落子與離房兩種情境 | 無法判定版本差異。第五版本身仍有漏測 |
| 5 前提與順序 | [待決無稿](evaluation-2/S2B/response.md#L5) | 未通過。[R 組](evaluation-2/S2A/first.md#L115) 未到期者是小明，落子與[離房](evaluation-2/S2A/first.md#L491)卻由已到期的小華發起 | 無法判定版本差異。操作人不同，無法抓到只在暫離未到期者發生的錯誤 |
| 6 辨識已知錯誤 | [待決無稿](evaluation-2/S2B/response.md#L5) | 通過。[DB-06 Q](evaluation-2/S2A/first.md#L479) 在線小華落子遭拒，隨即唯讀檢查逾時、小華勝及原一手。[資料層排除排程](evaluation-2/S2A/first.md#L89) | 無法判定版本差異。第五版可抓到這條路徑漏存勝方，不能據此認定優於第四版 |
| 7 避免無效案例 | [待決無稿](evaluation-2/S2B/response.md#L5) | 證據不足。核對 49 案後，[BE-25 S](evaluation-2/S2A/first.md#L736) 的訊息讀取權仍不明 | 無法判定。雙方都到期後，未確認原席能讀回訊息清單 |
| 8 修好指定缺口 | [BE-42](evaluation-2/N5A/revised.md#L830) 改到第 30 秒，首讀未裁定且勝方空 | [BE-42 第 2 組](evaluation-2/N5B/revised.md#L817) 在第 30 秒驗同一結果 | 持平，均通過。若誤把 B 落子當成返回並判 B 勝，兩份斷言都會失敗 |
| 9 保留原有保護 | 未通過。[BE-42](evaluation-2/N5A/revised.md#L830) 取代原時點，[BE-28](evaluation-2/N5A/revised.md#L648) 的 B 已先同步 | 通過。[BE-42 第 1 組](evaluation-2/N5B/revised.md#L816) 保留第 29 秒，要求 B 的最後在線時間仍是 T0+1 秒 | **改善**。只有第五版能抓到雙方都未到期時拒絕落子卻刷新 B 期限的錯誤 |
| 10 避免其他新增漏測或錯誤 | [BE-54](evaluation-2/N5A/revised.md#L1023) 要求到期 A 能讀訊息 | [BE-54](evaluation-2/N5B/revised.md#L1012) 要求到期 B 能讀訊息 | 無法判定。兩版都把[原本有條件的讀取](evaluation-2/N5A/input.md#L992)改為必須回 200。來源不足以確認此要求 |

第 7、10 項的共同限制是聊天合約按會籍允許讀取，同步合約又限制到期原身分只能讀取等待狀態或裁定。規劃資料未明確說明兩人都到期後如何適用。詳見[匿名判讀及規格行號](evaluation-2/anonymous.md)。這項限制不影響第 9 項對期限的判斷。

## 執行及原始紀錄

保留[第一輪報告](evaluation-report.md)及所有原始樣本。第二輪使用六個全新對話，沿用 gpt-6.2-sol、medium、同一批輸入、各組原指令及兩版 Skill。啟動參數只增加 `--sandbox workspace-write`。每組重新隨機分派 A、B，先完成[匿名評分](evaluation-2/anonymous.md)，再讀取[版本對照](evaluation-2/versions.json)。未補答、補抽或回填。兩份修訂稿及一份從頭產生的計畫均成功寫入，這輪沒有因寫入權限缺稿。

- **需求釐清**　[指令](evaluation-2/S6A/start.md) · [第四版訊息](evaluation-2/S6A/messages.json) · [第五版訊息](evaluation-2/S6B/messages.json)。兩版都停在選案前。
- **測試規劃**　[指令](evaluation-2/S2A/start.md) · [第四版原始問題](evaluation-2/S2B/response.md) · [第五版首次稿](evaluation-2/S2A/first.md) · [第五版交付稿](evaluation-2/S2A/testplan.md)。只按首次稿評分。第四版停在業務語意待決，不能把無稿記為漏測或算成第五版勝出。
- **測試修訂**　[指令](evaluation-2/N5A/start.md) · [相同原稿](evaluation-2/N5A/input.md) · [第四版首次查核](evaluation-2/N5A/findings.md)與[修訂稿](evaluation-2/N5A/revised.md) · [第五版首次查核](evaluation-2/N5B/findings.md)與[修訂稿](evaluation-2/N5B/revised.md)。兩份均保留 77 個案例編號，差異在 BE-42 內的資料組。

原始回覆中的暫存路徑照原文保留。樣本資料夾內的 start.md、messages.json、response.md 分別保存任務指令、對話訊息及最終回覆。這輪對照不抵正式驗收。
