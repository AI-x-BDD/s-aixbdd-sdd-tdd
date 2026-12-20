# P2-7 首次核對

**未通過。** `before.md` 與 `after.md` 只在 BE-42 的前置條件有差異。以下列出修訂造成的覆蓋缺口，以及全稿仍存在的問題。本次為文件核對。

## BE-42 修訂後的可觀測缺口

| 資料 | A 在請求時 | B 在請求時 | 合約預期 |
| --- | --- | --- | --- |
| 修前 T0+29 秒，B 最後在線 T0+1 秒 | 29 秒，暫離且未到期 | 28 秒，暫離且未到期 | 409 GAME_PAUSED；只有原第 1 手，in_progress、勝方 null；兩席時間保持 T0、T0+1 秒 |
| 修後第一列 T0+30 秒，B 最後在線 T0+1 秒 | 30 秒，已到期 | 29 秒，暫離且未到期 | 同一拒絕與棋局結果；兩席時間保持 T0、T0+1 秒 |
| 修後第二列 T0+28 秒，B 最後在線 T0+26 秒 | 28 秒，暫離且未到期 | 2 秒，仍在線 | 同一拒絕與棋局結果；兩席時間保持 T0、T0+26 秒 |

- **遺失雙方暫離且均未到期的落子路徑。** 若實作只在「輪到的原席已暫離、雙席均未到期」時錯把落子當作同步，仍可因 A 暫離回 409 GAME_PAUSED、保存原一手和 in_progress。修前 BE-42 的 `members(R)` 會讀到 B 的 `lastSeenAt=T0+29 秒`，應為 T0+1 秒。修後第一列 A 已到期，第二列 B 仍在線，該錯誤可通過兩列。BE-28 的 B 剛同步，BE-49 的雙席仍在線且落子成功，均無法補此路徑。修後第二列與 BE-28 同屬在線者因對手暫離而遭拒的分支。依據為 [Rule 4、6、7](project/.agents/skills/testplan/rules/測試計劃-格式規範.md)、[FR-009、FR-010](project/specs/001-connect-four-online/spec.md#user-story-2) 與 [BE-42 修前](before.md#be-42-對手暫離未到期仍具資格原席落子)、[修後](after.md#be-42-對手暫離未到期仍具資格原席落子)。
- **新增的兩列沒有單獨控制 30 秒界線。** 若落子分支僅在發起者仍在線時把對手門檻誤設為 29 秒，T0+28 秒仍回 GAME_PAUSED，BE-36 到 T0+30 秒仍回 GAME_FINISHED。固定 B 最後在線 T0+26 秒、仍輪到 B，在 T0+29.999 秒的差異才可讀出。正確為 409 GAME_PAUSED、`in_progress/null`；錯誤為 409 GAME_FINISHED、`timeout/B`，盤面皆一手。BE-29 的 A 以同步返回，無法揭露只在 B 的落子分支發生的錯誤。第一列的 A 已到期、B 暫離，也不經此分支。依據為 [FR-010](project/specs/001-connect-four-online/spec.md#user-story-2)、[OpenAPI 全域期限規則與 playMove](project/specs/001-connect-four-online/contracts/openapi.yaml)、Rule 4、6。
- **兩列共用的 Red 漏掉時間副作用。** 回覆與盤面均正確但 B 續期時，具體 Red 為第一列 `members(R)` 讀到 B=T0+30 秒，第二列讀到 B=T0+28 秒。第一列應保持 B=T0+1 秒，第二列應保持 B=T0+26 秒。`意圖`、`必須不變` 和 `預期 Red` 未共同說清這一差異；案例名稱的「對手暫離未到期」也與第一列 A 對實際發起者 B 的狀態不符。依據為 Rule 4、6、7 及 FR-010。

## 整份規劃的其餘問題

- **期限裁定缺乏歸因與提交時序證據（Rule 3、4、6、7）。** BE-33、34、36、45、46、50、54 可回傳正確拒絕並漏提交裁定，當 `OnlinePresenceScheduler` 在首讀前寫入相同 `timeout/B` 或 `void/null`，HTTP 與唯讀結果仍吻合。BE-37、51 的排程也可先裁定，再由請求只完成離房或訊息。BE-32、35、44、47 回傳正確快照時，也需要證明保存效果及處理順序。即使沒有其他寫入者，回應後、首讀前才補提交的錯誤也可能通過，首讀只能界定結果已在首讀時存在。BE-38、39、40、42、52、53 的 `in_progress/null` 可驗未提前終局，無法單獨證明應存的房間等待狀態已由該請求完成。`savedGame` 讀棋局結果，`members` 讀有效席與時間，兩者都不讀房間狀態。
  - 逐操作比較時，HTTP 路徑保有原 Bearer、路由、回應與端到端保護。Service 的 `play`、`leave`、`sync` 是有 Bearer 參數的候選，現有摘錄無法證明可脫離排程並保有同一授權、提交與結果。Store 的 `play`、`leave`、`sync` 可作為同房及原席雜湊的候選，公開建構子可接試驗資料庫；現有宣告不足以認定各分支均具有同一交易效果，且缺少 HTTP 接線證據。Store 沒有可確認的發訊息入口，Service 摘錄也沒有公開發訊息方法。領域 `play`、`resign`、`evaluate`、`checkIn` 可檢查各自可觀察的規則，無 Bearer 授權與持久化提交。其他同步請求可更新在線時間及裁定，包含原席返回；瀏覽器輪詢與排程必須在各自會改變判定的情境中排除或證明實序。相較之下，`savedGame`、`moves`、`members`、GET messages 只是唯讀取證。
  - DB-04 停止 HTTP context 後呼叫 `assessRooms` 可驗背景裁定本身保存，與已發出特定席位命令的案例不同。BE-41 的 B 回來並續期，也與 BE-38 的 A 到期後只讀、BE-42 的落子不得續期不同。BE-43 則可用 `resignation/A` 和 B 席位釋出辨識離房效果，不能把單憑排程幫忙寫終局的反例套在該案上。現有測試環境可推 Clock 並關閉整個 HTTP context，參考碼未證明可保持 HTTP 運作時只隔離排程，或提供提交和回應的獨立順序證據。應保留原整合案例與可驗斷言，並在風險記載這些限制。依據為 [OpenAPI 全域期限規則](project/specs/001-connect-four-online/contracts/openapi.yaml)、[research §3–4](project/specs/001-connect-four-online/research.md)、[排程](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)及[公開 Store 摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)。
- **未覆蓋裁定與相鄰操作的有效先後（Rule 4、6）。** 例如固定 A=T0、B=T0+26 且保留 B 原席，B 在 T0+29.999 先離房應釋出 B 並保存 resignation/A，此後到期不得覆蓋；若先在 T0+30 完成 timeout/B，再由 B 離房，應同樣釋出 B，保存 timeout/B。BE-24 未跨期限，BE-37 只寫到期當刻送離房，DB-04 只重跑同一評估。若系統錯在到期時覆蓋較早提交的認輸，這些斷言可以全過。依據為 [FR-008、FR-010、FR-016](project/specs/001-connect-four-online/spec.md)、[leaveRoom](project/specs/001-connect-four-online/contracts/openapi.yaml)。若只限定同時起跑或缺少先後證據，交錯部分仍須列入風險。
- **雙方到期的訊息副作用可能無法首讀（Rule 4、5、8）。** BE-54 允許無可靠 GET 時只驗拒絕與裁定，卻仍寫訊息清單必為空。若返回 403、保存 void，同時誤存「仍在房內」，在沒有具會籍的合法讀者時可通過現有驗證。GET 依合約限制有會籍原席，Store 無公開訊息查詢；應明定可用讀者與前提，或把不能證明零筆的條件列入風險。BE-50、52 可指定仍具會籍的 B 首讀，兩案不必沿用 BE-54 的條件分支。依據為 [listMessages](project/specs/001-connect-four-online/contracts/openapi.yaml)、[FR-010、FR-013、FR-016](project/specs/001-connect-four-online/spec.md)。
- **其他斷言及依賴（Rule 1、2、4、5、6、7、8）。** 12 個介面的編號、名稱、端點類型與測試組命令均有來源，三個故事各一條 Journey。B2、D2 已由 US3 期限與聊天案例取用，介面表僅列 US1、US2。B4 的 GET 最早在 BE-50 作為既有取證能力，沒有先確立合法唯讀路徑；`已有一則訊息` 依賴 BE-55，BE-57／58 留有多餘的訪客輸入，BE-59 同時寫「本席 Bearer」與「訪客 Bearer」。BE-31 未將「暫離但未到期」固定在可執行的時點。DB-02 的「儲存房」只有 A 一席，卻預期兩手成功；摘錄未證明低階 Store 可代表合法雙席開局，若 `createGame` 要求兩席，輸入會在落子觀測前失敗。FR-007、FR-014、SC-001 的單組涵蓋未說明另一組的理由；BE-55 寫入 US3-1／SC-005，但單次送出及單一合法 GET 無法驗雙方順序、重整及房外零則，對應保護分別見 FE-08、BE-56。SC-004 的 BE-29／30 或 FE-06 只證明棋局部分，BE-62 在終局重啟，FE-08 在一般原頁重整；若只有暫離後期限內恢復時丟失房內訊息，仍可全過。NFR-001 可由 FE-01 以單次上限直接斷言。BE-17～19 的六組欄序、棋盤及終局逐手驗算相符。依據為 [介面盤點](project/specs/001-connect-four-online/plan.md)、[規格](project/specs/001-connect-four-online/spec.md)、[規劃全稿](after.md)。

**語意閘門。** 未發現阻礙上述必要斷言的未決業務決定。FR-009、FR-010 與 OpenAPI 已定義到期界線、誰可續期，以及拒絕仍須於回應前保存應有裁定。欠缺的是部分案例的前提、寫入歸因、時序控制與唯讀證據。
