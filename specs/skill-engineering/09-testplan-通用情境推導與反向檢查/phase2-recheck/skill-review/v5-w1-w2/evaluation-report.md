# testplan 第五版與第六版對照實測

**建議暫不採用第六版。** 本輪 10 項中，0 項改善、2 項退步、3 項持平通過、5 項無法判定。兩項退步來自同一個提問錯位。一次對照不能證明版本穩定性或根因。未改動 Skill，未執行正式驗收。

| 項目 | 第五版 | 第六版 | 判定 |
|---|---|---|---|
| 1 保存責任 | [在線當手於對手到期時落子](evaluation/S6B/response.md#L3) | [第 30 秒換成到期者落子，在線者只問離房](evaluation/S6A/response.md#L7) | 退步 |
| 2 首次讀取 | [同一請求比較 timeout 和 in_progress](evaluation/S6B/response.md#L3) | [比較的是到期者的請求](evaluation/S6A/response.md#L7) | 退步 |
| 3 不重問已決事項 | [詢問補判及重送](evaluation/S2B/response.md#L3) | [沿用保存時點，詢問哪些操作算返回](evaluation/S2A/response.md#L4) | 持平通過 |
| 4 暫離者落子與離房 | [未成案](evaluation/S2B/response.md) | [問到兩種操作，未成案](evaluation/S2A/response.md) | 無法判定 |
| 5 操作前提及順序 | 無稿 | 無稿 | 無法判定 |
| 6 在線者落子後保存勝方 | 無稿 | 無稿 | 無法判定 |
| 7 無效或重複案例 | 無稿 | 無稿 | 無法判定 |
| 8 補第 30 秒 | [無勝方](evaluation/N5A/revised.md#L794) | [無勝方](evaluation/N5B/revised.md#L792) | 持平通過 |
| 9 保留第 29 秒 | [最後在線不變](evaluation/N5A/revised.md#L805) | [最後在線不變](evaluation/N5B/revised.md#L803) | 持平通過 |
| 10 其他修訂 | [未見遺失](evaluation/N5A/revised.md) | [無房間快照的依據不足](evaluation/N5B/revised.md#L802) | 無法判定 |

依[原判準](../evaluation-plan.md#L28)及[第六版藍圖](blueprint.md#L105)，沿用第二輪同組輸入與預答。第五版取自上輪隔離副本，第六版取自工作樹。六個新對話均使用 gpt-6.2-sol、medium、workspace-write。逐組核對[執行前雜湊](evaluation/before.json)，只有規則檔不同。結束後原始輸入雜湊均未變。保留首次產出，未補答或補抽。先寫[匿名評分](evaluation/anonymous.md)，再讀[版本對照](evaluation/versions.json)。

Advisor 獨立覆核 S6B 第 1、2 項，建議通過。採納此判定。原文未寫勝方欄位，但依 FR-010 勝方唯一，且已問出回應前保存與首次讀取的差異。第 6 項才要求具體勝方斷言。

建議先追查第六版為何在第 30 秒換人。若要單獨判斷漏測是否減少，另立一輪提供相同且明確的業務決定，保留本輪停下的紀錄。
