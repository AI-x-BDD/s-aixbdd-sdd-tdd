# P2-7 首次核對

未通過。對照 [修前規劃](before.md) 與 [待核對規劃](after.md)，唯一差異在 BE-34 前置條件。以下依 [全部規則](project/.agents/skills/testplan/rules/測試計劃-格式規範.md) 核對完整稿。未發現需要回到 P2-2 請規格權責者決定的必要業務語意。

## BE-34 修訂差異

- **第一列已到 30 秒，但現有斷言抓不到漏做期限處理。** 小明最後在線 T0，於 T0+30 s 到期。持原憑證且輪到行棋的小華最後在線 T0+10 s，已暫離 20 秒、仍未到期，落子不得視為重連。依 [FR-009、FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1) 與 [OpenAPI 全域期限規則及 moves](project/specs/001-connect-four-online/contracts/openapi.yaml#L11)，正確結果是拒絕落子、保留原棋步並完成應有的等待／資格處理。只用五秒暫停規則回 409 GAME_PAUSED、完全漏做 30 秒處理的實作，也會留下相同的一手、in_progress、空勝方與相同時戳。這些讀取值無法分出小明已到期或僅暫離，也無法證明等待狀態已保存。後續 sync 可自行重評，不足以補證。
- **第二列改變的不只時間。** T0+28 s 時小明離線 28 秒且尚未到期，小華自 T0+26 s 同步僅過 2 秒，仍在線；此列驗到的是在線行棋者面對暫離對手的五秒暫停。正確結果同樣是 409 GAME_PAUSED、仍一手、in_progress、無勝方，但小華最後在線應維持 T0+26 s。前置條件的「各列原值」與「必須不變」寫死的 T0+10 s 相衝突，正確實作也會被後者判錯。BE-37 的 T0+5 s 列已驗同一角色資格的暫停與不續期，其 4.999 s 列更能分辨門檻兩側。新增列不能補證第一列的期限處理；若錯誤地在 28 秒提早把小明標為到期，而且未外顯為終局或其他已斷言值，這一列也看不出來。依 Rule 4、5、6、7。

## 逐條核對

1. **Rule 1** — 12 個介面編號、名稱、端點類型與 [plan.md](project/specs/001-connect-four-online/plan.md#系統介面盤點) 一致，也各歸入一組。F2 的 User Story 欄僅列 US1，但 FE-08、FE-09 以 F2 觀察 US2 的鎖盤與續局。
2. **Rule 2** — 故事依賴與案例類型排序成立。DB-02 用公開 addMember 建立第二席，但 DB-01 只驗 registerRoom／members。後續沒有首次驗證 addMember 的斷言，DB-02 可在席位建立失敗時繼續測棋步。依 [公開 Store 宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt#L19) 與 [案例 DB-01、DB-02](after.md#db-01-保存房間與原席)。
3. **Rule 3** — 已有直接 Store seam 與不可取代的 HTTP／UI 保護，但比較未完整。BE-22～36 只列 HTTP 目標及唯讀觀測，Seams 把 Store 的 assessRooms、sync、play、leave 一起標為 DB-03 起，DB-03 實際只呼叫 assessRooms。依 [research.md §3–4](project/specs/001-connect-four-online/research.md#3-持久化競態與重啟) 及公開宣告，須逐情境核對 Service 的同角色 play／leave／sync、Store 的 tokenHash、時鐘和交易條件。豁免身分或只建盤的 Game／Store 寫入不能代替同角色命令。Domain 的 evaluate／checkIn 等可檢查運算，不能證明 Bearer、提交或 HTTP。messages 缺少有證據的獨立同效命令，現有風險已記錄這項限制。
4. **Rule 4** — 每故事恰有一個 Journey。BE-22～36、50～54 的 Red 多只寫「不符」，未給會讀到的錯誤值。例：BE-22 若正確回 403 但漏寫，獨立首讀可能仍為 in_progress／勝方空；若排程已保存 timeout／小明勝，現行 HTTP 斷言全過。排程及其他同步或命令可改寫，Store 唯讀首查只排除觀測本身改寫，無法辨別提交者。DB-03 是隔離執行評估，DB-04 只證明 29.999 秒續期，均不能替 BE-22 的原命令歸因。其他等待列如 BE-25、26、51 同樣讀不到由 in_progress 保留的等待狀態。BE-50～52 的拒絕後 GET 被限在成功分支，可能回正確 403 卻多存一則訊息，現有觀測不會看到。
5. **Rule 5** — [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml#L11) 已指定受影響操作即使被拒也要在回應前保存應有裁定；[moves](project/specs/001-connect-four-online/contracts/openapi.yaml#L128) 明分棋步不變與期限裁定，現有差異屬斷言及觀測問題。另 BE-33／36 雖斷言已到期方時戳不變，未區分有效方有無正確完成到期情境中的續期；如同步當下已有終局，沿用風險段記錄的時戳範圍限制。
6. **Rule 6** — 表面上各 FR、NFR、SC 與故事驗收情境都有映射。BE-34 的第二列不能計為 30 秒驗收。FE-08、FE-10 對 SC-004 分別看到盤面／訊息，個別案例未同時斷言期限內恢復後的原席、盤面、手數及已確認訊息，不能由各自走過的前置流程推定完整保護。
7. **Rule 7** — 資料重置、時鐘、首手及 Fixtures 均有定義。BE-12 的 U46 超出環境已定義的 U1～U42，無具體可用 UUID；BE-34 兩列在線時戳矛盾如上。FE-08 只指定恢復網路和重整時點，未鎖定伺服端第一個 sync 的處理時點與小明在判定時仍在線的具體條件，可能將合法返回跨進逾期分支。
8. **Rule 8** — 案例主要使用公開 HTTP、Store 及畫面；未見要求私有方法的案例。環境「隔離交易」寫入測試 helper 名稱 OnlineTestEnvironment 和 connect，應保留所需的公開資料庫連線能力描述，能力證據可放 Seams／風險。該環境只供停用 HTTP 與排程後的直接 Store 命令，不能套用到仍需 HTTP 的 BE-34。

本次為文件核對，未執行應用或測試，也未修改規劃稿。
