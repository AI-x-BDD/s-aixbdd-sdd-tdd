# P2-7 首次核對

核對對象為 [修訂後完整規劃](after.md)，以 [修前規劃](before.md) 比對。逐條核對結果為未通過。有可判定的案例與取證缺口，本次未發現 BE-42 所需的業務決策閘門。

## BE-42（Rules 3–7）

| 版本／資料 | B 送第 2 手時 A／B 距最後在線 | A／B 資格 | 依據所要求的結果 |
| --- | --- | --- | --- |
| 修前：B 在 +1 秒同步，+29 秒送出 | 29／28 秒 | 皆暫離、皆未到期 | 409 GAME_PAUSED；原一手、in_progress、勝方 null；A／B 時間為 T0／T0+1 秒 |
| 修後第一列：B 在 +1 秒同步，+30 秒送出 | 30／29 秒 | A 已到期；B 暫離、未到期 | 同一拒絕及棋局結果；維持等待 B 返回或到期；A／B 時間為 T0／T0+1 秒 |
| 修後第二列：B 在 +12 秒同步，+28 秒送出 | 28／16 秒 | 皆暫離、皆未到期 | 同一拒絕及棋局結果；A／B 時間為 T0／T0+12 秒 |

依據為 [FR-009、FR-010](project/specs/001-connect-four-online/spec.md#functional-requirements-1)、[OpenAPI 的共同期限規則與落子拒絕分支](project/specs/001-connect-four-online/contracts/openapi.yaml#L11)、[D3 的兩個時間門檻](project/specs/001-connect-four-online/data/data-model.dbml#L117)。同房原席 B 有合法原憑證、確實輪到 B、棋局及手數相符，第 2 欄可落。B 在 +12 秒同步可確認在線，即使當時因 A 暫離而仍暫停。落子不構成再次返回。

- **修前反例仍可通過修後兩列。** 若落子在雙方仍未到期時，把對手最後在線滿 29 秒錯當成可提前裁定的條件，仍回 409 GAME_PAUSED、仍只有原一手，卻在 +29 秒寫入 timeout、勝方 B，修前案例在首次 `savedGame` 的 in_progress／null 會失敗。修後第二列的 A 只有 28 秒，第一列的 A 已到期，皆未走到該錯誤分支。BE-28 的 B 在線，BE-29／41 是會更新在線時間的同步，BE-36 的 A 已到期且 B 在線，BE-39 的發起者已到期，BE-49 是成功落子，皆不能抵用。修後第一列新增的到期等待仍有獨立價值。
- **時間斷言與 Red 欄不一致。** 前置條件末句要求兩席時間都維持，正式「必須不變」只寫仍有效的席。第一列若只把 A 的時間由 T0 改寫到 T0+30 秒，同時保留 409、原一手、in_progress、勝方 null 及 B 的時間，僅按正式斷言仍會通過。首讀 `members` 已有能力區分。另一個可觀測錯誤是 B 被落子續期到請求時刻，原「預期 Red」僅描述提前裁定或落子成功，漏列時間差異。
- **首次觀測未涵蓋已保存的等待狀態。** 錯誤可回 409 GAME_PAUSED、保存原一手與 in_progress／null、保持兩席時間，但讓房間仍以 playing 保存。兩個指定 Store 查詢均無房間 status。後續同步可更新在線時間並補寫房間狀態。第一列與第二列都需區分可見拒絕、棋局保存及房間等待狀態。依 [OpenAPI 共同規則](project/specs/001-connect-four-online/contracts/openapi.yaml#L11)、[D1 房間狀態](project/specs/001-connect-four-online/data/data-model.dbml#L45) 與 [公開查詢型別](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt#L3)。

## 整份規劃的交叉查核

- **Rules 3、4：到期期限案例的歸因不足。** 例如 BE-33／34、BE-45／46、BE-50／54，可由目標請求正確拒絕但漏寫，讓定時評估在請求前或在回應與首讀之間寫入正確 timeout／void，所有斷言通過。兩席的其他同步也可能改寫，Fixture 排除了這些請求，但未排除 HTTP context 內的排程。若排除其他寫入者，相同錯誤會使首次 `savedGame` 讀到 in_progress／null。BE-32／35／41／44 的同步快照另能驗回應時點，但若排程先完成，快照與首讀仍不能歸因於同步本身。BE-42 的兩列不應產生終局，排程在相同時間可先建立 paused，亦可掩蓋落子漏保存等待狀態。依 [plan.md 的完成責任](project/specs/001-connect-four-online/plan.md#L71)、[研究的能力限制](project/specs/001-connect-four-online/research.md#L29) 和 [排程宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java#L9)。
- **候選邊界缺少比較及取捨。** HTTP 與 UI 保留真憑證、接線和呈現。相應 Service 的 `play`、`sync`、`leave` 接受原授權，但宣告未證實可在無排程環境建立同一交易。Store 的 `play`、`sync`、`leave` 分別接受同席 tokenHash 及明確時間，能作為不啟 HTTP 的隔離候選；拒絕分支是否完成提交、授權是否等價仍須證據，且不保護 Bearer 傳輸。領域 `play`、`evaluate`、`checkIn`、`resign`／`finish` 可驗各自邏輯，但沒有同一授權及提交效果；`addMove` 也缺身分與期限語意。`assessRooms` 可獨立寫入，DB-04 證明的是定時路徑規劃，不能抵用落子、同步、離房或發訊息歸因。同步只對「同步」是同一目標操作，用它觀測落子會改寫結果。 `savedGame`、`members`、`moves` 與訊息 GET 為各自結果的唯讀觀測，訊息 GET 不能提交訊息，未見公開 Service／Store 發訊息宣告。若沒有證據可隔離排程或辨認提交者、順序，需在風險中逐一限制這些案例的歸因及等待狀態涵蓋。依 [研究 §3–4](project/specs/001-connect-four-online/research.md#L29)、[Service](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java.txt#L9)、[Store](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt#L17)、[領域宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java.txt#L8)。
- **Rules 2、6、7：角色與前提無法重現。** 「一手 API 局」以 A 為已走第 1 手的先手，所以第 2 手是 B。「期限前一手」又用 A 固定指最早到期者，仍只規定由 B 在 T0 後續期。BE-33／39／45 要求最早到期 A 也輪到落子，但現有步驟未建立「最早到期者為次手」的角色映射。若照原 Fixture 綁席，會先遇到錯誤玩家條件，不能隔離期限的 403。等時兩席的案例亦須明定無唯一最早到期者時所用憑證。BE-42 的 B 為次手，兩列本身無此矛盾。BE-31 的「A 暫離但未到期」也未指定從 T0 推進到哪個值。依 [Fixtures](after.md#L75)、[BE-31–45](after.md#L649) 及 [落子合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L121)。
- **Rules 4–6：部分欄位的錯誤、斷言與標註不相符。** BE-33／36／45 的 Red 漏寫「正確拒絕但首讀沒有應有的 timeout／void」；BE-39 與 BE-50／52／54 用「仍有效的席」無法斷言已到期發起者沒有被續期。BE-37 已釋出的 B 不能再列為仍有效席並靠 `members` 比時間，該摘錄只取有效席；原規劃需區分可讀的席位結果和不能讀的離席後時間。BE-48 的七手連四重啟可揭露終局改判，沒有 US2-4 的兩席到期裁定前提。BE-54 的 GET 取證寫成條件式，若不能證明仍有會籍及合法讀者，則「訊息仍空」沒有可執行的斷言；例如拒絕且棋局正確作廢，但多存一則訊息仍可能通過所列可執行檢查。依 [Store 讀取摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt#L40)、[D1、D3](project/specs/001-connect-four-online/data/data-model.dbml#L57)、[訊息 GET 合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L248)。
- **Rule 6：雙頁涵蓋有缺口。** FE-08 只在房外頁嘗試加入，沒有檢查房外訪客實際讀寫房內訊息時看見對應錯誤。BE-56／59 支持 HTTP 拒絕，FE-10／11 支持成員輸入提示，皆不觀察房外錯誤的畫面。例如房外頁見不到內容、但加入時不顯示原因，FE-08 仍可通過。FR-002／US1-2 也只有後端的拒絕斷言。FR-007 的候補與關房只有後端斷言，FR-014 的純文字只在畫面組驗證；涵蓋表下未逐項說明另一組的理由。依 [三故事驗收情境](project/specs/001-connect-four-online/spec.md)、[FE-08](after.md#L1114) 與 [需求涵蓋](after.md#L1179)。
- **Rules 1、7、8：其他規劃檢核。** 12 個介面編號、名稱、端點類型與分組一致，所列命令有研究依據。D1–D4 的斷言來源寫成 DBML 檔內不存在的分組名稱（實為 `online_*_data`），應以實際表／群組定位。每故事恰一條 Journey，案例順序與具名 Fixture 大致成立。BE-31、BE-56 等仍需寫出實際請求值和具名起點；見 [案例](after.md#L649)、[資料定義](project/specs/001-connect-four-online/data/data-model.dbml#L139)。
