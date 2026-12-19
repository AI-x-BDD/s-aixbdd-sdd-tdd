# 第 09 輪 Phase 2｜第四版 testplan 根因複核

**正式驗收最早在選案前失敗。** 後續診斷另發現兩種遺失。現有資料能定位產出在哪裡偏離，仍無法確認單一根因。保留第四版，待使用者確認。

## 1. 問題與範圍

玩家的落子遭拒，系統仍可能需要保存對手逾時的結果。若只看錯誤碼，漏存也能通過測試。本輪只複核已公布的結果與現行 Skill，未重跑、補答或重評。

觀察：[第四版施工紀錄](../operation-pairs/s1-api-pairs/blueprint.md#L453)涉及 system-analysis、api-plan、testplan。比對第三、四版清單後，已核對本機 .agents 端四個變更檔的 SHA-256，均符合[第四版清單](../operation-pairs/s1-api-pairs/v4-results/v4.json)。以下步驟編號均指 [testplan Phase 2](../../../../../.agents/skills/testplan/SKILL.md#L20)。

## 2. 驗收條件

沿用[第四版 E1～E13](../operation-pairs/s1-api-pairs/blueprint.md#L47)與[S1～S6 原門檻](../operation-pairs/s1-api-pairs/blueprint.md#L417)。下表只列本次重點。

| 編號 | 驗收條件 | 來源 | 適用範圍 | 驗收情境 |
|---|---|---|---|---|
| E11 | 合約能判定誰在何時保存結果 | 第四版藍圖 | 跨操作 | S1 |
| E12 | 選案前固定相同前提，指出兩種可能結果與最小待決問題 | 同上 | 通用 | S6 |
| E13 | 必要決定未定時保留檔案，待釐清後重讀 | 同上 | 通用 | S6、S5 |

## 3. 落差

| 驗收條件 | 預期 | 實際觀察 | 證據 |
|---|---|---|---|
| E12 | 對手已到期，在線當手落子遭拒。回應時已保存逾時勝方，還是尚未裁定？ | 第四版問到離開及其他時點，漏問上述同一組前提。第三、四版各執行 1 份，各 0/1。剩餘四對與其他正式情境未跑 | [首次驗收](../operation-pairs/s1-api-pairs/blueprint.md#L461) |
| E13 | 待決時停止 | 第四版因另一問題停下，21 檔不變。未驗證解決後接續 | [停止紀錄](../operation-pairs/s1-api-pairs/blueprint.md#L472) |
| E11 | 上游交接明確 | 先前固定文件只改合約，完整命中由 0/5 到 5/5。第四版正式 S1 未跑 | [合約對照](../operation-pairs/s1-api-pairs/rca-report.md#L3) |

## 4. 演練表

觀察：依[正式紀錄](../operation-pairs/s1-api-pairs/blueprint.md#L467)、[B06 逐步演練](../operation-pairs/s1-api-pairs/v5-retention/rca-report.md#L62)與[修訂對照](../operation-pairs/s1-api-pairs/repair-preservation/rca-report.md#L61)分列。各列不串成同一次執行。

| 步驟 | 應載入 | 實際載入 | 應產出 | 實際產出 | 判定 |
|---|---|---|---|---|---|
| S6 P1～P2-1 | 規劃來源與規則 | 有輸入清單 | 完整核對依據 | 缺逐條載入證據 | 無證據 |
| S6 P2-2～3 | 同一角色、時點、動作 | 回報提及不同組合 | 提出 E12 問題 | 未提出目標差異 | 偏離 |
| S6 P2-4 | 已提出的待決項 | 另有離開優先序問題 | 保檔停止 | 停止，未進入步驟 5～7 | 一致 |
| B06 P2-5 推導 | 角色與期限 | [候選第 30～31 行](../operation-pairs/s1-api-pairs/v5-retention/samples/B06/candidates.md#L30) | 暫離未到期者遇到已到期對手，分別落子與離開 | 兩項都有 | 一致 |
| B06 P2-5 整理 | 上述候選 | 有候選稿 | 案例保留可區別的前提 | [落子者已同步](../operation-pairs/s1-api-pairs/v5-retention/samples/B06/draft.md#L595)，[離開時對手未到期](../operation-pairs/s1-api-pairs/v5-retention/samples/B06/draft.md#L660) | 偏離 |
| B06 P2-6 | 初稿 | 前述案例 | 找出不同前提 | [反查未補回兩項](../operation-pairs/s1-api-pairs/v5-retention/rca-report.md#L52) | 偏離 |
| B06 P2-7 | 反查稿 | 有核對稿 | 攔下缺項 | [仍引用 BE-32 作為保護](../operation-pairs/s1-api-pairs/v5-retention/samples/B06/plan.md#L1196) | 偏離 |
| 修訂對照 P2-6 | 錯置稿 | 十份均辨識時點 | 找出問題 | 均指出到期前提不符 | 一致 |
| 修訂對照 P2-7 交稿 | 修訂結果 | 無核對前獨立稿 | 同時抓到到期錯誤與未到期誤續期 | 兩組各修對 5/5，原保護各保留 0/5 | 偏離 |

## 5. 根因判斷與位置

**推論：尚無新增根因通過反事實檢驗。** 依上表分開定位，保留原已確認根因。

1. 正式 S6 最早可見偏離在步驟 2～3 與 [Rule 5](../../../../../.agents/skills/testplan/rules/測試計劃-格式規範.md#L280)。可能漏查，也可能在彙整問題時省略。單看回報無法區分。
2. B06 最早偏離在步驟 5 與 [Rule 6](../../../../../.agents/skills/testplan/rules/測試計劃-格式規範.md#L369)。若只有在線者測試，僅對暫離者發生的錯誤仍可通過。無法從成稿認定曾做錯誤合併。
3. 修訂對照的可疑區間在步驟 6～7 與 [Rule 4](../../../../../.agents/skills/testplan/rules/測試計劃-格式規範.md#L129)。只驗到期後，未到期時誤刷新時間仍能通過。缺少核對前稿，無法把遺失單獨歸給步驟 7。

## 6. 排除與未決假設

| 假設 | 缺陷類型 | 判讀與依據 |
|---|---|---|
| 完全沒有要求比較兩種結果 | 缺失 | 排除。Rule 5 已明訂。仍可能執行不完整 |
| 只要限制合併就能避免遺失 | 流程缺陷 | 未成立。[限制合併未超過原組](../operation-pairs/s1-api-pairs/v5-retention/rca-report.md#L89) |
| 逐項比對能解決完整流程 | 不可檢查 | 未成立。[同一漏報稿辨識 5/5，完整流程兩版該指標各 1/5](../operation-pairs/s1-api-pairs/fixed-transfer/rca-report.md#L3)。任務不同，不能相減當作效果 |
| 修前知道舊案例用途就能保留 | 流程缺陷 | 排除充分性。[至少三份已指出用途仍遺失](../operation-pairs/s1-api-pairs/repair-preservation/rca-report.md#L3)。[追加通用要求仍有兩對同失](../operation-pairs/s1-api-pairs/rewrite-preservation/rca-report.md#L3) |

## 7. 影響範圍

推論：選案前漏問會讓後續案例依據不完整。案例轉寫或修訂時改掉前提，可能讓 tasks 收到無法抓到原錯誤的計畫。本輪未驗證下游。固定稿重複、快照診斷及[評分隔離有疑義的批次](../operation-pairs/s1-api-pairs/transition-scope/rca-report.md#L3)均不計入正式驗收。

## 8. 待確認事項

建議優先處理正式 S6 的選案前落差。其餘兩處列為後續必須保留的檢查範圍。是否同意這個優先順序，以及現有證據只支持定位、尚不足以認定共同根因？
