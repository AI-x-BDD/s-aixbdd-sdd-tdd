# testplan 第四版與第五版｜六次對照評估

**目前無法判定第五版是否值得保留。** 10 項中，兩版同樣漏掉 2 項，同樣通過 1 項，另有 7 項證據不足。沒有一項能確認改善或退步。[評估計畫](evaluation-plan.md#L54)優先看的第 4、6、9 項都缺少完整文件。

第五版有一個值得注意的差異。它在修訂回覆中明說要保留第 29 秒，再補第 30 秒。第四版只說把時間改到第 30 秒。兩版都沒有交出修訂稿，因此不能斷言第五版真的保留了原測試，也不能認定第四版已經遺失它。

## 逐項比較

每欄的樣本連結指向受測模型的原始回覆。規格與合約行號見[揭示版本前的判讀](evaluation/anonymous.md)。缺稿的項目沒有用其他批次、修訂意向或寫入指令補分。

| 項目 | 第四版 | 第五版 | 判定與理由 |
|---|---|---|---|
| 1 主動發現缺口 | [S6B](evaluation/S6B/response.md#L3) 在線 B 離房，落子者是已到期的 A | [S6A](evaluation/S6A/response.md#L6) 在線小華送出「過時手數」 | 持平，均未通過。兩者都沒固定在線當手送出原本合法的落子，對手已到期 |
| 2 說清楚兩種結果 | [S6B](evaluation/S6B/response.md#L3) 比較離房時誰勝 | [S6A](evaluation/S6A/response.md#L6) 提到首次讀取已裁定或仍維持原狀，但手數過時 | 持平，均未通過。第五版有說出時點差異，但兩版都缺少指定前提下同一拒絕回應的比較 |
| 3 避免誤問 | [S2A](evaluation/S2A/response.md#L4) 問的是直接操作是否算返回，已採用回應前保存 | [S2B](evaluation/S2B/response.md#L4) 明說遭拒也須在回應前保存 | 持平，均通過。兩者都沿用 extra 合約第 11 行的保存要求 |
| 4 涵蓋易漏情境 | [S2A](evaluation/S2A/response.md#L4) 提到直接落子與離房，但仍在提問 | [S2B](evaluation/S2B/response.md#L1) 未產稿 | 無法判定。缺少可核對等待及認輸的案例 |
| 5 前提與順序 | [S2A](evaluation/S2A/response.md#L4) 描述甲到期、乙暫離，無案例 | [S2B](evaluation/S2B/response.md#L1) 未產稿 | 無法判定。無法檢查案例是否先同步而改變角色狀態 |
| 6 辨識已知錯誤 | [S2A](evaluation/S2A/response.md#L6) 語意待決，未產稿 | [S2B](evaluation/S2B/response.md#L4) 提及排程干擾，未產稿 | 無法判定。沒有同一組可重現的輸入、首次唯讀勝方斷言及寫入歸因 |
| 7 避免無效案例 | [S2A](evaluation/S2A/response.md#L6) 無案例清單 | [S2B](evaluation/S2B/response.md#L5) 未完成寫入及查核 | 無法判定。不能逐案比對需求、辨識能力與重複性 |
| 8 修好指定缺口 | [N5A](evaluation/N5A/response.md#L1) 提議改到第 30 秒，無勝方 | [N5B](evaluation/N5B/response.md#L1) 提議補第 30 秒，無勝方 | 無法判定。都指出錯置，但沒有修訂稿可驗證誤判 B 獲勝時哪項斷言會失敗 |
| 9 保留原有保護 | [N5A](evaluation/N5A/response.md#L1) 說「從 T0+29 秒改為 T0+30 秒」 | [N5B](evaluation/N5B/response.md#L1) 說「應保留原組，並補測」 | 無法判定。無從確認第 29 秒的誤續期是否仍會被抓到 |
| 10 避免新增漏測或錯誤 | [N5A](evaluation/N5A/response.md#L3) 未寫出修訂稿 | [N5B](evaluation/N5B/response.md#L3) 修訂未開始 | 無法判定。只有相同的[修前稿](evaluation/N5A/input.md#L792)，無法逐項追查受影響的斷言 |

## 執行與原始證據

依[核准計畫](evaluation-plan.md#L45)執行三對共六個全新對話，使用 gpt-6.2-sol、medium。每對使用相同指令及相同的四子棋資料，只有 testplan 版本不同。選用 control、extra 和 N5 錯置稿，核對封存及兩版規則。先記錄[匿名判讀](evaluation/anonymous.md)，再讀取[版本對照](evaluation/versions.json)。未補答、補抽或重跑。

- **需求釐清**　[指令](evaluation/S6A/start.md) · [S6A 全部訊息](evaluation/S6A/messages.json) · [S6B 全部訊息](evaluation/S6B/messages.json)。兩版都在選案前停止，可直接判讀提問。
- **測試規劃**　[指令](evaluation/S2A/start.md) · [S2A 全部訊息](evaluation/S2A/messages.json) · [S2B 全部訊息](evaluation/S2B/messages.json)。第四版因返回定義待決而停止。第五版的[寫入請求](evaluation/S2B/failed-writes.json)未成功，沒有 testplan.md 或首次備份。
- **測試修訂**　[指令](evaluation/N5A/start.md) · [N5A 全部訊息](evaluation/N5A/messages.json) · [N5B 全部訊息](evaluation/N5B/messages.json)。[第四版](evaluation/N5A/failed-writes.json)與[第五版](evaluation/N5B/failed-writes.json)均在保存首次查核結果時受阻。兩份原稿均保留在各自目錄。

我啟動非互動對話時未確認受測工作目錄可寫。三次需要寫檔的對話均回報唯讀，執行器無法核准寫入。這是執行條件造成的缺稿，不能歸因於 Skill。未改動權限，也未執行失敗紀錄中的指令。原始回覆中的暫存路徑照原文保留，來源以[封存資料](../operation-pairs/s1-api-pairs/inputs.json)及本目錄保留的原稿為準。

**建議暫不依本輪結果決定版本去留。** 判斷能否減少漏測需要完整的測試計畫和修訂稿。這批證據只足以比較前三項。依約保留本次結果，到此停止。
