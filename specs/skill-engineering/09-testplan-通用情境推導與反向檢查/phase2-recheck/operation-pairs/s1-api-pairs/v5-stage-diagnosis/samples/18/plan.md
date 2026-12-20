# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：本目錄的 `spec.md`、`plan.md`、`research.md`、`techstack.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`，及 `research.md` 引用的專案根 `reference/`。納入房間、落子、終局、續局、聊天、資料復原、既有模式與雙頁同步。
- **不納入**：
  - 對戰技能依使用者決定排除。
  - 公開配對、會員、排行榜、跨裝置接管、歷史對局清單、再戰及單方重開依 `spec.md` 排除。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先建立入房、準備、棋局與同步。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 需要可保存及讀回的有效房間、席位和一手棋。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 從既有席位聊天，重用原身分、期限、重啟及首次唯讀觀測。 |

- US1 建立公用房間和棋局。US2 需要這些操作來驗證續局。US3 需要房內身分、可確認的棋局及續局行為。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md §2、O1/O3/O5、§4` | US1 | 雙頁畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md §2、O2、§3.4、§4–5` | US1 | 雙頁畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md O3、§3.4、§4–5` | US2 | 雙頁畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md O4、§4–5` | US3 | 雙頁畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml createRoom/joinRoom/markReady` | US1 | 後端與資料 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml playMove、Move、GameSnapshot` | US1、US2 | 後端與資料 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml syncRoom/leaveRoom、info.description` | US1、US2 | 後端與資料 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml sendMessage/listMessages、Message` | US3 | 後端與資料 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml d1_room_membership` | US1、US2、US3 | 後端與資料 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml d2_game` | US1、US2 | 後端與資料 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml d3_presence` | US2、US3 | 後端與資料 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml d4_messages` | US3 | 後端與資料 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端與資料  |  B1–B4、D1–D4  |  JUnit 5、HTTP、公開 Store、隔離 MySQL  |  `mvn -f connect-four/backend/pom.xml verify` |
| 雙頁畫面  |  F1–F4  |  Playwright Chromium，正式雙頁及受控回應順序  |  `npm --prefix connect-four/frontend run test:e2e` |

- 兩組工具與命令由 `research.md` §3–4、`techstack.md` 及 `plan.md` Source Code 提供。HTTP 欄位以最新 OpenAPI 為準。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### US1 與朋友從建房玩到終局
| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom/joinRoom/ready/play/members/moves/savedGame` | D1、D2 | 席位競合、棋局生成、收據及棋步保存 | HTTP 認證解析與畫面 |
| `POST /api/online/rooms/{roomId}/rooms`、`…/join`、`/api/online/rooms/{roomId}/ready` | B1 | 入房、準備與 HTTP 拒絕 | 兩頁控制的呈現 |
| `POST /api/online/rooms/{roomId}/moves`、`/api/online/rooms/{roomId}/sync`、`/api/online/rooms/{roomId}/leave` | B2、B3 | 玩家授權、合法步、結果、同步、釋位 | 實際 DOM 與對手顯示速度 |
| 模式選單、等候、棋盤與結果 | F1、F2 | 正常雙頁流程、回合開關、回應亂序、既有模式 | 具體資料庫交易歸因 |

HTTP 候選由 API 合約確認。research.md §3 與 `reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt` 確認公開 Store 與三個純讀入口。`OnlineRoom.play/snapshot` 可驗輸入棋步與規則，不經真席位、收據與交易。`OnlineRoomService.create/join/ready/play/leave/sync` 帶授權宣告，但建構與完整配線證據不足，目前以 HTTP 涵蓋傳輸與授權。

### US2 離線後在期限內續局
| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.sync/leave/assessRooms` 及 `savedGame/members/moves` | D2、D3 | 各命令影響、保存勝方及最後在線 | Spring 排程呼叫與 HTTP 傳輸 |
| `POST /api/online/rooms/{roomId}/sync`、`/api/online/rooms/{roomId}/leave`、`/api/online/rooms/{roomId}/moves` | B2、B3 | 認證、期限錯誤、重啟相同結果 | 若排程未隔離，難由單一快照證明寫入者 |
| 原頁重整、等待重連、離開與終局 | F2、F3 | 實際 UI 狀態、原分頁資格與鎖盤 | 精確資料交易次序 |

research.md §3–4 與 `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java` 允許同資料庫重啟；業務時鐘可前進。`reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 在 online 宣告每次執行後延遲 1 秒。其實際啟用及注入時鐘尚待開發驗證，前景分頁也可能送出有副作用的同步。

### 期限裁定的公開候選與首讀

以下比較依 `specs/001-connect-four-online/spec.md` FR-008～FR-011、FR-016、`contracts/openapi.yaml` 的 info.description、playMove、syncRoom、leaveRoom、sendMessage、listMessages、`plan.md` 系統介面盤點、`data/data-model.dbml` D1～D4 與 `research.md` §2～4。Store 公開宣告與唯讀實作摘錄位於 `reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt`。直接 Store 案例只啟動資料庫，使用原席位的合法憑證摘要、原房、原局、原請求識別及相同指定時鐘。各案例於受測操作前確認基準，操作後立即由另一連線唯讀；期間沒有 HTTP、其他玩家、背景評估或補做同步。下列 DB 案例是待實作接線的規劃。

| 情境、原操作與整合案例 | 可能替代寫入者或別的公開邊界 | 選擇與首讀 |
| --- | --- | --- |
| BE-26 對局中小明直接離開 | HTTP 與服務 leave、Store leave；對手 sync 或定時評估在 T 不能產生 resignation | BE-26 首次離開回應與 savedGame 已可辨識，先於重送和對手同步；沿用 DB-05 驗讀者能立即看到持久結果。 |
| BE-27、BE-28、BE-29 小明同步，對手年齡 4.999999、5、5.000001 秒 | 同時在線時背景可維持 playing；5 秒起也能先標 away/paused。自己的同步可恢復小明在線，別人同步不能代辦。Store sync 可執行同席報到；領域 evaluate/checkIn 不保存。 | HTTP 依回應斷言三個界線；DB-06 存檔以驗個別續期，但不當作 5 秒暫停寫入者證據。Store members 只讀時間，沒有無副作用的 room.status 首讀；不主張 HTTP 暫停的寫入歸因。 |
| BE-30 暫停時在線、合法當前席嘗試落子 | T+5 的準備同步或定時評估可先暫停；均不能保存這手棋。Store play 保留原當前席並可直接執行，但此案只驗已暫停時拒絕。 | 沿用 BE-30 回應和唯讀棋步；已有暫停前提，沒有新增同一個拒絕測試。 |
| BE-33 已到期小華同步，存留方在線 | 背景、兩席同步與有資格操作皆可能先寫 timeout。Store sync 可帶同一逾期席身分；evaluate 只算結果。 | DB-07 首讀 savedGame timeout 小明勝、members 小華仍 T。BE-33 保留 HTTP 與不可操作資格。 |
| BE-34 在線小明同步，小華已到期 | 背景、兩席同步與有資格操作皆可能先寫 timeout；DB-07 的逾期發起者不可代替此案。 | DB-09 以小明 H1 單獨執行，首讀相同 timeout 與原對手時間。BE-34 保留 HTTP。 |
| BE-35 已到期小華同步，另一席離線仍具資格 | 定時評估可保持 paused；有資格的小明同步卻能終結等待。Store sync 保留原逾期發起者。 | DB-10 單獨用 H2；回傳狀態為 paused，首讀無勝方、雙席時間相同。BE-35 保留不可操作的 HTTP 斷言；既有等待不是新的終局寫入。 |
| BE-36 未到期但離線的小明同步 | 定時評估與逾期席同步在兩席均未回來時只能等。只有小明同步能讓同席返回並以 timeout 取勝。 | DB-11 以同一原席 sync，首讀 timeout 與小華原時間；BE-36 可用小明自己的回應及唯讀首讀驗可見結果。禁止另一小明分頁同步。 |
| BE-37 雙席恰到期，原席同步 | 定時評估、對手同步、落子、離開和發訊都可能先保存 void。DB-08 證明直接評估而非同步。 | DB-12 執行原小明的同步，首讀 void、無勝方；BE-37 保留 HTTP。 |
| BE-38 在線小明落子，逾期小華，正輪小明 | 定時評估、兩席同步、離開、發訊可能先保存 timeout。HTTP 與服務 play 執行原身分但現有能力無法獨立建服務；Store play 可帶相同身分、局、手、欄和時間。 | DB-13 在線小明分組，首讀 timeout 且原一手，BE-38 保留 HTTP 的拒絕與結果。 |
| BE-39 逾期小華落子，正輪小華而小明在線 | 同上，且 DB-13 的小明組不能驗證逾期角色仍觸發必要保存。 | DB-13 逾期小華分組，首讀同裁定且不改雙席時間；BE-39 保留 HTTP 資格。 |
| BE-40 在線小明離開，對手到期 | 背景與其他期限操作可先寫 timeout，之後離開只釋位；Store leave 保留原角色與釋位交易。 | DB-14 以小明獨立 leave，首讀 timeout 勝方仍小明、有效會員無小明，避免誤判 resignation。BE-40 保留 HTTP。 |
| BE-41 逾期小華離開，小明在線 | 背景與其他期限操作可先寫 timeout。另一合法席 leave 無法代替本案。 | DB-14 以逾期小華獨立 leave，首讀 timeout 且仍保留兩席與時間；BE-41 保留 HTTP 拒絕。 |
| BE-42 小明仍有資格但處離線，當前手為小明；BE-43 逾期小華，當前手為小華 | 定時評估只會保持等待，小明同步會改成 timeout。Store play 能保留兩種當前手；savedGame/members 可看到不加棋、不續期、無勝方，但無法單獨查房 status。 | 保留 BE-42/43，不先同步；看回應與首讀。保存的 paused 時點缺獨立唯讀證據；不能把不變的 in_progress 當成寫入證據。 |
| BE-44 尚具資格但離線的小明離開 | 定時評估只會等待；小明的同步是返回，會錯換為小明 timeout 勝；Store leave 保留原身分、期限前提與釋位交易。 | DB-15 以小明獨立 leave，首讀 resignation、勝方小華；BE-44 保留 HTTP。 |
| BE-45 逾期小華在仍需等待的房離開 | 背景只會保持等待；對手同步會產生另一結果，不能用來讀。Store leave 帶相同憑證摘要。 | BE-45 立即讀 savedGame/members 可找出錯誤的認輸、釋位或續期；因沒有新的裁定而沿用原案。 |
| BE-47 雙席到期、當前原席發出落子；BE-48 雙席到期、原席離開 | 同步、定時評估、其他到期操作可先存 void。Store play/leave 可分別帶同一原席憑證摘要、合法請求、時鐘並獨立執行；DB-12 的同步、自動評估皆不能替代兩個原業務發起者。 | 保留 HTTP 錯誤及首讀 void；使用 DB-13/14 的雙席到期組以原命令逐一證明交易歸因。 |
| BE-66 雙席到期、原席發訊 | 同步、定時評估、落子及離開可先存 void，但不能執行原發訊；無聊天交易 seam。 | 保留 HTTP 拒絕和 savedGame 首讀。歸因缺排程控制與公開聊天交易；若原席到期後 GET 也遭拒，沒有合法的獨立訊息首讀，無法證明拒絕未誤寫訊息。 |
| BE-46 已確認連四後原席回來 | 任一寫入端都不得覆寫確定終局。B3 sync 是原操作，背景及讀取不能代替返回資格。 | 沿用 BE-46：確認已保存連四後才送同步，立即比較回應及唯讀。 |
| BE-60 在線小明發訊，小華到期 | 背景、兩席同步、落子與離開能先寫 timeout。GET 只讀訊息；Store 沒有發訊宣告，Service 無發訊宣告；其他操作不能寫原聊天收據、原訊息與序號。 | 保留 HTTP POST + 首讀 savedGame、members、GET；成功快照也驗 timeout。可歸因訊息提交與未續期，無法單獨歸因 timeout。 |
| BE-61 逾期小華發訊，小明在線 | 同上可先寫 timeout；GET 和 Store 均不能以逾期操作者嘗試發訊；以在席對手發訊會走別的授權分支。 | 保留 HTTP 拒絕與三個首讀，無新增訊息或續期；歸因限制同 BE-60。 |
| BE-62 小明未到期但仍離線發訊 | 背景僅保持 paused，若小明同步則改成 timeout；其他入口不能提交此訊息。 | 保留 HTTP 成功、paused 快照、首次唯讀時間與訊息；禁止額外同步。可查錯誤續期如何把等待換成勝負。 |
| BE-63 小華已到期但另一席仍離線且未到期時發訊 | 背景可維持等待；小明同步會終結等待但無法代辦小華的授權檢查。 | 保留 HTTP 拒絕與各首讀，驗訊息、時間及裁定不變；GET 無法證明 room.status 的保存時點。 |
| BE-64 聊天 GET，原席離線仍具資格 | GET 與 members/savedGame 都沒有業務寫入。POST sync 才能同席續期；若先使用就會掩蓋錯誤。 | 原案以 GET 為目標，再讀 members。同步不得用作補充觀測。 |

- 上表的 HTTP 案例以手動送單一目標請求及唯讀查詢排除其他使用者、輪詢與事後修復。參考 online 排程每次執行後延遲 1 秒，時鐘前進不足以控制排程。應用接線、背景觸發先後、寫入來源未由該環境證實。公開 Service 的方法宣告未提供可單獨完成相同授權和交易的建構證據；排程呼叫到 Service 的方法在摘錄未提供公開宣告。公開領域 `play/resign/evaluate/checkIn` 能算規則，不能證明身分、提交或寫入者。Store 的 `createRoom/addMember/createGame/addMove` 為較低操作，不能代替包含收據、權限與時間判定的原交易。Store 的 `assessRooms` 是獨立寫入者；DB-08 保留背景業務入口，未證明 Spring 自動排程接線。
- 其他受干擾結果的首讀沿用原有案例。建房／加入：DB-01/02 先讀 members，BE-05 以原收據和席位識別判重送，第三人不能重寫同一有效席；準備：DB-03/BE-07 比對兩份開局識別與 savedGame，重送不能補成另一局；落子與終局：DB-04、BE-10～23 先查 savedGame/moves，後續同步只用於驗另一席可見；補位：BE-24 在新人加入前讀 ready；認輸：BE-26 在重送前讀裁定；聊天：BE-49、BE-52～57 和 BE-65 以唯讀 GET、必要時 savedGame 確認順序、拒絕保留、重啟與盤面。畫面晚到：FE-02 交付版本 8 後先觀測，暫不交付其他輪詢，避免更新後顯示正常掩蓋回退。FE-01、FE-06～09 保留實際傳輸和畫面結果，無法憑畫面辨識後端寫入者。

### US3 在同一房間交換訊息
| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `POST /api/online/rooms/{roomId}/messages`、`GET `/api/online/rooms/{roomId}/messages` | B4、D4 | 有權讀寫、排序、重送、長度、持久復原 | 純文字是否被 DOM 重新當成標記 |
| `OnlineRoomStore.members/savedGame` | D3、D2 | 聊天期間不該變更的在線時間、原棋局 | 訊息內容、寫入命令是否由 HTTP 單獨造成逾時 |
| 聊天區、重整與房外顯示 | F4 | 發訊者、順序、純文字呈現與房外隔離 | 實際儲存異常的歸因 |

合約 B4 的 GET 只讀且不續期。提供的 Java 公開宣告無可確認的聊天寫入方法。D4 由重啟跨同一資料庫，以 B4 公開介面取證。

## 測試資料與環境

### 環境

- **資料庫**：每個 DB 或後端案例啟用獨立 MySQL 8.4 `connect_four_test` schema 並完成遷移，案例結束銷毀；重啟案例在同一案例內跨 HTTP 生命週期保留同一資料庫。直接 Store 案例以公開 JDBC 連線建構 Store，開始業務操作前 HTTP 必須未啟動或已關閉。
- **HTTP 與資料庫**：由隔離服務接遷移過的同一 MySQL。每案例新資料與新憑證；所有關鍵首讀避開有副作用的同步。
- **雙頁**：本地隔離前後端服務使用 5194、8194，實際 Chromium 瀏覽器分開 BrowserContext。案例前清空測試資料並重建瀏覽器情境，原頁重整案例保留同頁身分。NFR 兩頁都在前景且無設定網路延遲；其他情境的特定斷線依案例。
- **前端回應順序**：同一款 Chromium，僅讓指定版本的回應依案例次序送抵公開畫面；其他輪詢回應在完成比較前不交付。
- **時間**：時鐘起點 T=2026-12-13T00:00:00Z，期限場景依案例設到指定時間。固定時鐘本身不限制背景定時評估的執行次序。
- **先手**：預設固定小明；需要小華先手的資料分支另固定小華。日期和先手注入依 research.md §3–4 與參考 OnlineTestEnvironment。
- **身分與操作輸入**：小明、小華、小美、阿文為獨立分頁憑證。在直接 Store 案例，R1、A1/A2/A3 與 O1–O99 為測試提供的合法 UUID。O<n> 取 `00000000-0000-4000-8000-` 加 12 位補零十進位 n；R1 與席位 ID 使用 n=1001–1004；各 H 為原憑證的不同 32 位元組摘要，各 Q 為原請求的 32 位元組摘要，同請求重送用同一值。HTTP 系統回傳識別由建立／加入／準備回應提供，不寫死。房碼 NOTFOUND 在隔離資料庫不分配。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 單席資料房 | K7M4PX、小明 A1 | 以 R1、K7M4PX、A1、小明、H1、O1、Q1、T 呼叫 registerRoom | US1 DB-01 之後 |
| 雙席資料房 | A1 小明與 A2 小華 | 單席資料房，小華在 T 以 K7M4PX、A2、小華、H2、O2、Q2 呼叫 joinRoom | US1 DB-02 之後 |
| 資料房空盤 | 資料房小明先手、手數 0 | 雙席資料房，用 H1/O4/Q4、H2/O5/Q5 分別 ready(R1)，T，固定小明先手 | US1 DB-03 之後 |
| 資料房一手棋 | 資料房小明第 1 欄一手 | 資料房空盤，小明 H1/O6/Q6 在 T 呼叫 play(R1,gameId,1,1) | US1 DB-04 之後 |
| 在線對手期限資料房 | 小華最後 T，小明最後 T+26，原一手；T+30 小明在線 | 依資料房空盤與一手棋的方式；需小明下一手的一組在開局固定小華先手，且由小華 H2 落第 1 手；小明於 T+26 以 H1 呼叫 sync(R1, H1, 該時點的 Clock)。只啟動資料庫 | US2 DB-06 之後 |
| 離線對手期限資料房 | 小華最後 T，小明最後 T+10，原一手；T+30 小明暫離 | 依資料房一手棋建立；若需小明下一手，開局固定小華先手並由小華 H2 落第一手。小明於 T+10 以 H1 呼叫 sync(R1, H1, 該時點的 Clock)。只啟動資料庫 | US2 DB-06 之後 |
| 小明單席房 | 小明及動態房碼 | 小明以已標明憑證、O1、暱稱小明送 POST /api/online/rooms | US1 BE-01 之後 |
| 雙席等候房 | 小明紅、小華黃 | 小明單席房，小華用 O2、動態房碼、暱稱小華送 POST /api/online/rooms/join | US1 BE-02 之後 |
| 在線空盤 | 雙席及已開局空盤 | 雙席等候房。用 O4/O5 分別 POST /api/online/rooms/{roomId}/ready，T，固定小明先手 | US1 BE-07 之後 |
| 在線一手棋 | 小明先手，小華下一手 | 在線空盤，小明在 T 用 O6、已取得 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves | US1 BE-08 之後 |
| 小明當前的一手棋 | 小華先手，小明下一手 | 依在線空盤兩席建局，這次固定小華先手；換小華用 O6、已取得 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves | US1 BE-08 之後 |
| 同欄六手 | 第 1 欄交替六手 | 在線空盤，小明、小華以不同 O6 至 O11 依序送第 1 到第 6 手、columnNumber=1 | US1 BE-08 之後 |
| 直向七手終局 | 小明直連四 | 在線空盤，同一局兩席以 O6–O12 交替發第 1 到第 7 手，欄 1、2、1、2、1、2、1 | US1 BE-17 之後 |
| 雙頁空盤 | 獨立兩頁、同房已準備 | 小明「線上雙人」建房，小華輸入回傳房碼及小華暱稱加入，各按「準備」，固定小明先手 | US1 FE-01 之後 |
| 雙頁一手棋 | 雙頁原位，各見同一顆棋 | 雙頁空盤，小明按第 1 欄，確認小華也看到一手，小華輪到 | US1 FE-01 之後 |
| 在線對手期限房 | 小華最後 T，小明最後 T+26；在 T+30 時小明仍在線 | 依案例 actor 採在線一手棋或小明當前的一手棋；T+26 秒由小明 POST /api/online/rooms/{roomId}/sync，其他請求不主動交付 | US2 BE-30 之後 |
| 離線對手期限房 | 小華最後 T，小明最後 T+10；在 T+30 時小明 away 未到期 | 依案例 actor 採在線一手棋或小明當前的一手棋；T+10 秒由小明 POST /api/online/rooms/{roomId}/sync，其他請求不主動交付 | US2 BE-30 之後 |
| 兩則房內訊息 | 原一手棋，列表為 (1,小明,你好)、(2,小華,將軍) | 在線一手棋；兩人分別依次用 O30 POST /api/online/rooms/{roomId}/messages「你好」及 O31「將軍」 | US3 BE-49 之後 |

**驗算**：BE-17／18／19／20 分別於第 7、7、13、13 手首次形成直、橫、右上斜、右下斜連四。BE-21 的第 42 手首次形成小華橫向連四。BE-22 前 41 手及第 42 手均無連四，且 42 格均滿。T+26 到 T+30 相隔 4 秒；T+10 到 T+30 相隔 20 秒，至 T+40 則恰 30 秒。

## 測試案例

每個 TDD Slice 與 Acceptance Journey 是一個紅燈 → 綠燈 → 重構循環。`tasks` 把每個案例拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例不屬於 TDD 循環，由 `tasks` 排成 `[非 TDD]` 任務。

各欄位的用法：

- **前置條件** → Arrange：依「Fixtures」表的建立方式建立引用的 Fixture，再做本案例列出的步驟。TDD Slice 不以「接續」引用其他案例。
- **輸入** → Act：使用寫出的具體值。
- **觀測通道**：Assert 只從這裡列出的回應、回傳值或畫面讀值。
- **預期輸出** → Assert：本案例要驗證的一個行為結果。Acceptance Journey 的第 n 條對應輸入的第 n 步。
- **必須不變** → Assert：輸入前已經存在、輸入後必須相同的狀態。只從觀測通道讀取，不另做會改變狀態的操作。沒有這種狀態時寫「無」並寫出原因。
- **意圖**、**預期 Red** → 意圖驗證：意圖只寫一個要防止的錯誤；預期 Red 寫這個錯誤發生時，從觀測通道會讀到的值。功能還沒實作時的失敗（例如路由不存在的 404）不寫在預期 Red。
- **需求依據**：意圖被破壞時會違反的需求。流程經過、但沒有斷言的需求不列。
- **量測步驟**、**通過門檻**、**執行時機**：只用在 NFR 驗證。量測步驟寫重複的操作與次數，使用具體值；通過門檻寫可以直接判定通過或失敗的數值條件；執行時機寫在哪個案例或 User Story 之後執行。NFR 驗證的類型、介面／seam、意圖、前置條件、觀測通道與需求依據，用法同 TDD Slice。

比對方式：

狀態碼、錯誤碼、枚舉、字串、可見文字、ID 與單一數值以等於比對（大小寫及空白原樣）；hex 色比對瀏覽器解析後的同一 RGB。相同、原值、不變指拿指定觀測通道與操作前基準值逐欄比較。棋盤比較 6×7 個格子，底列的業務列序由 1 起，回傳 board 從頂列開始；僅列改動格時，其餘格保持基準。列表的「依序」比較位置和筆數，「恰為」比較完整集合及筆數，有指定序號時亦比較位置。「含」要求相符項存在；「不含」搜尋整份可見回應。「非空」至少有一個字元，「null」比較 JSON null 或同語意的回傳空值。資格用原憑證與房間 ID 實際送請求，分辨成功與拒絕；畫面停用驗證各欄不可提交，HTML 文字驗證顯示內容與結構。延遲以同一單調時計的兩時間點相減，門檻小於等於 2000 毫秒。

### US1 與朋友從建房玩到終局

- **Independent Test**：由 FE-01 驗證。

#### DB-01 建房可讀回初始席位

- **類型**：TDD Slice
- **介面／seam**：D1／`registerRoom`、`members`
- **意圖**：防止建房回傳席位卻未保存。
- **前置條件**：環境段「資料庫」
- **輸入**：小明用輸入房識別 R1、房碼 K7M4PX、席位 A1、憑證摘要 H1、O1 與請求摘要 Q1，在 T 呼叫 `registerRoom`。
- **觀測通道**：回傳 Admission；隨即用另一次連線經 `members(R1)` 讀取。
- **預期輸出**：Admission 的房、席等於 R1、A1；members 恰為小明 A1 紅席 ready=false，最後在線等於 T。
- **必須不變**：無。操作前沒有該房的可比狀態。
- **預期 Red**：回傳 A1，但 members 為空。
- **需求依據**：FR-001、FR-015

#### DB-02 候補並發僅填一席

- **類型**：TDD Slice
- **介面／seam**：D1／`joinRoom`、`members`
- **意圖**：防止競逐同一空席時保存第三席。
- **前置條件**：Fixture「單席資料房」
- **輸入**：小華 A2、摘要 H2、O2/Q2 與小美 A3、H3、O3/Q3，同時用 K7M4PX 在 T 呼叫 joinRoom。
- **觀測通道**：兩個 Admission 結果；另一次連線經 members(R1) 首讀。
- **預期輸出**：恰好一個結果包含新 Admission；members 恰兩席，包含小明及成功方。
- **必須不變**：小明席位與暱稱等於操作前。
- **預期 Red**：兩個加入均可讀到新席，或 members 有 3 筆。
- **需求依據**：FR-002、FR-016

#### DB-03 雙方準備只保存一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`ready`、`members`、`savedGame`
- **意圖**：防止雙席競合準備保存兩局。
- **前置條件**：Fixture「雙席資料房」
- **輸入**：以小明 H1/O4/Q4、小華 H2/O5/Q5 在 T 並發呼叫 ready(R1)，固定小明先手。
- **觀測通道**：兩次 ready 的回傳及隨即以另一連線讀 savedGame(R1) 和 members(R1)。
- **預期輸出**：兩席均已準備。至少一份回傳有開局；所有有開局識別的回傳及 savedGame 指向同一局。空盤、小明先手、沒有勝方。
- **必須不變**：兩席識別、顏色和最後在線等於原值。
- **預期 Red**：兩次各得到不同棋局識別，或保存局不是回傳的開局。
- **需求依據**：FR-003、FR-015、FR-016

#### DB-04 同一棋步競合只保存一手

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`play`、`moves`、`savedGame`
- **意圖**：防止兩份同操作確認使棋步保存兩次。
- **前置條件**：Fixture「資料房空盤」
- **輸入**：小明 H1/O6/Q6 在 T 以同一棋局和同參數，並發呼叫 play 第 1 手第 1 欄兩次。
- **觀測通道**：兩份 Played 收據；另一次連線 moves(gameId) 和 savedGame(R1)。
- **預期輸出**：兩份原收據的 move 相同，棋步只有第 1 手第 1 欄；棋局結果 in_progress，回傳棋局的下一手為 2 且輪小華。
- **必須不變**：房間、棋局、先手與雙席識別等於原值。
- **預期 Red**：兩份確認的 move 不同或 moves 含第二筆。
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 建房回傳房碼

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房後無可分享的房碼。
- **前置條件**：環境段「HTTP 與資料庫」
- **輸入**：小明用原分頁憑證送 POST /api/online/rooms，{"operationId":"O1","nickname":"小明"}。
- **觀測通道**：HTTP 回應。
- **預期輸出**：201；room.code 非空；status=waiting；youMemberId 等於小明，members 只有小明紅席且 game=null。
- **必須不變**：無。操作前沒有該房的可比狀態。
- **預期 Red**：201，但 code 為空或缺少小明有效席位。
- **需求依據**：FR-001、US1-1

#### BE-02 房碼加入原房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止合法加入配置到另一房間。
- **前置條件**：Fixture「小明單席房」
- **輸入**：小華送 POST /api/online/rooms/join，{"operationId":"O2","code":"小明建房回傳房碼","nickname":"小華"}。
- **觀測通道**：HTTP 回應及 members(roomId)。
- **預期輸出**：201；房間 ID 等於建房 ID；members 恰有小明紅席、小華黃席；youMemberId 等於小華席。
- **必須不變**：小明身分、座位與房碼等於建房值。
- **預期 Red**：201 但房間 ID 和建房不同。
- **需求依據**：FR-001、US1-1

#### BE-03 未知房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止未知房碼仍可配置席位。
- **前置條件**：Fixture「小明單席房」
- **輸入**：小美送 POST /api/online/rooms/join，{"operationId":"O3","code":"NOTFOUND","nickname":"小美"}。
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND；錯誤回應不含房內快照。
- **必須不變**：無。輸入房碼未配置房間。
- **預期 Red**：201 且為未知碼分配出席位。
- **需求依據**：FR-002、US1-2

#### BE-04 房滿拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止房滿仍可配置席位。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小美送 POST /api/online/rooms/join，{"operationId":"O3","code":"小明建房回傳房碼","nickname":"小美"}。
- **觀測通道**：HTTP 回應及 members(roomId)
- **預期輸出**：409 ROOM_FULL；錯誤回應不含房內快照。
- **必須不變**：同房的既有席位等於操作前。
- **預期 Red**：201 且已有雙席的房出現小美。
- **需求依據**：FR-002、US1-2

#### BE-05 丟失加入回應可重送

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止相同加入請求配置第二個會員識別。
- **前置條件**：Fixture「小明單席房」。
- **輸入**：小華首次以自己憑證、O2、動態房碼、暱稱小華送 POST /api/online/rooms/join。確認首份回應已到 HTTP 觀測端，但不交付小華分頁。首讀後原樣重送。
- **觀測通道**：首份 HTTP 回應、重送 HTTP 回應及每次回應後的獨立連線 members(roomId)。
- **預期輸出**：兩回應 201；重送 receipt 與原 receipt 相同；同房仍恰兩席。
- **必須不變**：小明及小華席位等於重送前。
- **預期 Red**：重送得到另一個 memberId 或改成 ROOM_FULL。
- **需求依據**：FR-016

#### BE-06 操作 ID 改輸入衝突

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止沿用同一操作 ID 更換加入內容。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小華仍用加入時 O2 和同房碼，暱稱改成小強。
- **觀測通道**：HTTP 回應及 members(roomId)。
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：小華原 memberId、暱稱與座位等於原值。
- **預期 Red**：201 且回傳改名後的席位。
- **需求依據**：FR-016

#### BE-07 準備開局且重送不重開

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止重複確認準備使同一房多開棋局。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小明 POST /api/online/rooms/{roomId}/ready，{"operationId":"O4"}；小華 POST /api/online/rooms/{roomId}/ready，{"operationId":"O5"}；小華原樣重送 O5。各合法先手抽籤分別固定為小明及小華。
- **觀測通道**：依序讀回各 HTTP 回應。第一次開局後及重送回應後，立即使用 savedGame(roomId) 和 members(roomId) 讀取，不同步。
- **預期輸出**：小明操作後僅小明 ready=true 且 game=null。小華首送及重送均為 200、原收據與相同 game.id。首送後及重送後，savedGame 均與該 game.id 一致，棋步全空，首手為該組指定的原席位。首述 HTTP 盤面 42 格為空，moveCount=0、turnNumber=1、currentMemberId 等於先手；兩席 ready=true。
- **必須不變**：同一組的兩席身分、房間 ID 等於原值。
- **預期 Red**：重送回不同棋局 ID 或重新抽籤；首位準備就有 game。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-08 落子按重力堆疊並換手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同欄下一手不落在最低空格。
- **前置條件**：Fixture「在線空盤」
- **輸入**：小明 POST /api/online/rooms/{roomId}/moves，{"operationId":"O6","gameId":"原棋局 ID","turnNumber":1,"columnNumber":1}；以已確認第一手作前提，小華 POST /api/online/rooms/{roomId}/moves，{"operationId":"O7","gameId":"原棋局 ID","turnNumber":2,"columnNumber":1}。
- **觀測通道**：相繼 HTTP 回應及 moves(gameId)。
- **預期輸出**：第一手在第 1 欄第 1 列紅色，下一手小華；第二手在第 1 欄第 2 列黃色，game.moveCount=2、turnNumber=3、currentMemberId 等於小明。
- **必須不變**：房間與棋局識別等於操作前，第二手後第 1 欄底格仍是已確認紅棋。
- **預期 Red**：第二手回 rowNumber=1 且覆蓋第一手。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-09 另一席同步讀到確認盤面

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止對手同步讀不到已確認棋步。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：小華用原憑證 POST /api/online/rooms/{roomId}/sync，業務時鐘仍為 T。
- **觀測通道**：HTTP 盤面與原落子回應。
- **預期輸出**：200；盤面、moveCount=1、turnNumber=2、currentMemberId 小華，等於已確認落子；youMemberId 等於小華。
- **必須不變**：棋局、結果與快照內的席位等於原值。
- **預期 Red**：回 200 但 moveCount=0。
- **需求依據**：FR-004、FR-015、US1-4

#### BE-10 非當前席拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非當前席請求增加棋步。
- **前置條件**：Fixture「在線空盤」
- **輸入**：小華 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O20","gameId":"原棋局 ID","turnNumber":1,"columnNumber":1}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`；以固定 T 同步對照盤面。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：棋盤、棋步、手數和原結果等於操作前。
- **預期 Red**：HTTP 200 且 moves 多一筆。
- **需求依據**：FR-005、US1-5

#### BE-11 過時手數拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止過時手數請求增加棋步。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：小華 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O20","gameId":"原棋局 ID","turnNumber":1,"columnNumber":3}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`；以固定 T 同步對照盤面。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：棋盤、棋步、手數和原結果等於操作前。
- **預期 Red**：HTTP 200 且 moves 多一筆。
- **需求依據**：FR-005、US1-5

#### BE-12 舊棋局拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊棋局請求增加棋步。
- **前置條件**：Fixture「在線一手棋」，另用已驗證建房、加入及準備取得另一棋局 ID
- **輸入**：小華 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O20","gameId":"其他房實際建立的棋局 ID","turnNumber":2,"columnNumber":3}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`；以固定 T 同步對照盤面。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：棋盤、棋步、手數和原結果等於操作前。
- **預期 Red**：HTTP 200 且 moves 多一筆。
- **需求依據**：FR-005、US1-5

#### BE-13 越界欄拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界欄請求增加棋步。
- **前置條件**：Fixture「在線空盤」
- **輸入**：小明 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O20","gameId":"原棋局 ID","turnNumber":1,"columnNumber":0}；另在相同資料以 O21 送第 8 欄。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`；以固定 T 同步對照盤面。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：棋盤、棋步、手數和原結果等於操作前。
- **預期 Red**：HTTP 200 且 moves 多一筆。
- **需求依據**：FR-005、US1-5

#### BE-14 滿欄拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄請求增加棋步。
- **前置條件**：Fixture「同欄六手」
- **輸入**：小明 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O20","gameId":"原棋局 ID","turnNumber":7,"columnNumber":1}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`；以固定 T 同步對照盤面。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：棋盤、棋步、手數和原結果等於操作前。
- **預期 Red**：HTTP 200 且 moves 多一筆。
- **需求依據**：FR-005、US1-5

#### BE-15 房外不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止只有房碼的身分代替原座位落子。
- **前置條件**：Fixture「在線空盤」
- **輸入**：小美以自己的獨立憑證送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O22","gameId":"原棋局 ID","turnNumber":1,"columnNumber":1}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：403 ROOM_FORBIDDEN；回應不含房內快照。
- **必須不變**：savedGame 的識別、先手、棋步及結果等於操作前。
- **預期 Red**：HTTP 200 且已保存第 1 手。
- **需求依據**：FR-016

#### BE-16 HTTP 並發重送同一步

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 HTTP 重送被當兩次落子。
- **前置條件**：Fixture「在線空盤」
- **輸入**：小明以同一 O6 同時送兩次 POST /api/online/rooms/{roomId}/moves，{"operationId":"O6","gameId":"原棋局 ID","turnNumber":1,"columnNumber":1}。
- **觀測通道**：兩份 HTTP 回應與唯讀 moves(gameId)。
- **預期輸出**：兩份 200 的 receipt.move 相同；moves 僅第 1 手第 1 欄；下一手等於第 2 手小華。
- **必須不變**：房間、棋局與先手等於原值。
- **預期 Red**：重送回不同棋步，或資料多一手。
- **需求依據**：FR-016、SC-003

#### BE-17 直向確認終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止直向被錯判。
- **前置條件**：Fixture「在線空盤」，固定 T，小明先手。輪流以各自憑證和相符手數送出第 1 手起遞增的手數，各手用 O6 起依序遞增的 operationId，使用原 gameId；欄序列 [1, 2, 1, 2, 1, 2]；此前結果 in_progress。
- **輸入**：小明 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O17","gameId":"原棋局 ID","turnNumber":7,"columnNumber":1}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`，再由對手 sync 讀結果。
- **預期輸出**：200；status=finished、game.result=connect_four、winnerMemberId 等於 小明；moveCount=7；currentMemberId、turnNumber 等於 null；持久化與對手所見同結果。
- **必須不變**：前面已確認棋步等於前提。
- **預期 Red**：最後一手後 result 仍 in_progress 或返回其他結果。
- **需求依據**：FR-006、US1-6

#### BE-18 橫向確認終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止橫向被錯判。
- **前置條件**：Fixture「在線空盤」，固定 T，小明先手。輪流以各自憑證和相符手數送出第 1 手起遞增的手數，各手用 O6 起依序遞增的 operationId，使用原 gameId；欄序列 [4, 3, 5, 3, 6, 1]；此前結果 in_progress。
- **輸入**：小明 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O17","gameId":"原棋局 ID","turnNumber":7,"columnNumber":7}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`，再由對手 sync 讀結果。
- **預期輸出**：200；status=finished、game.result=connect_four、winnerMemberId 等於 小明；moveCount=7；currentMemberId、turnNumber 等於 null；持久化與對手所見同結果。
- **必須不變**：前面已確認棋步等於前提。
- **預期 Red**：最後一手後 result 仍 in_progress 或返回其他結果。
- **需求依據**：FR-006、US1-6

#### BE-19 向右上斜向確認終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止向右上斜向被錯判。
- **前置條件**：Fixture「在線空盤」，固定 T，小明先手。輪流以各自憑證和相符手數送出第 1 手起遞增的手數，各手用 O6 起依序遞增的 operationId，使用原 gameId；欄序列 [2, 4, 5, 5, 5, 3, 3, 4, 4, 4, 3, 6]；此前結果 in_progress。
- **輸入**：小明 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O23","gameId":"原棋局 ID","turnNumber":13,"columnNumber":5}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`，再由對手 sync 讀結果。
- **預期輸出**：200；status=finished、game.result=connect_four、winnerMemberId 等於 小明；moveCount=13；currentMemberId、turnNumber 等於 null；持久化與對手所見同結果。
- **必須不變**：前面已確認棋步等於前提。
- **預期 Red**：最後一手後 result 仍 in_progress 或返回其他結果。
- **需求依據**：FR-006、US1-6

#### BE-20 向右下斜向確認終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止向右下斜向被錯判。
- **前置條件**：Fixture「在線空盤」，固定 T，小明先手。輪流以各自憑證和相符手數送出第 1 手起遞增的手數，各手用 O6 起依序遞增的 operationId，使用原 gameId；欄序列 [4, 3, 3, 3, 6, 2, 3, 6, 5, 4, 5, 5]；此前結果 in_progress。
- **輸入**：小明 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O23","gameId":"原棋局 ID","turnNumber":13,"columnNumber":4}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`，再由對手 sync 讀結果。
- **預期輸出**：200；status=finished、game.result=connect_four、winnerMemberId 等於 小明；moveCount=13；currentMemberId、turnNumber 等於 null；持久化與對手所見同結果。
- **必須不變**：前面已確認棋步等於前提。
- **預期 Red**：最後一手後 result 仍 in_progress 或返回其他結果。
- **需求依據**：FR-006、US1-6

#### BE-21 第 42 手連四確認終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止第 42 手連四被錯判。
- **前置條件**：Fixture「在線空盤」，固定 T，小明先手。輪流以各自憑證和相符手數送出第 1 手起遞增的手數，各手用 O6 起依序遞增的 operationId，使用原 gameId；欄序列 [6, 5, 4, 5, 4, 3, 4, 2, 1, 2, 5, 2, 2, 5, 2, 7, 7, 7, 3, 2, 1, 4, 6, 3, 5, 4, 1, 5, 7, 4, 3, 3, 7, 1, 3, 7, 1, 1, 6, 6, 6]；此前結果 in_progress。
- **輸入**：小華 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O52","gameId":"原棋局 ID","turnNumber":42,"columnNumber":6}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`，再由對手 sync 讀結果。
- **預期輸出**：200；status=finished、game.result=connect_four、winnerMemberId 等於 小華；moveCount=42；currentMemberId、turnNumber 等於 null；持久化與對手所見同結果。
- **必須不變**：前面已確認棋步等於前提。
- **預期 Red**：最後一手後 result 仍 in_progress 或返回其他結果。
- **需求依據**：FR-006、US1-6

#### BE-22 滿盤無連四確認終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤無連四被錯判。
- **前置條件**：Fixture「在線空盤」，固定 T，小明先手。輪流以各自憑證和相符手數送出第 1 手起遞增的手數，各手用 O6 起依序遞增的 operationId，使用原 gameId；欄序列 [5, 3, 4, 4, 5, 1, 7, 5, 1, 7, 2, 6, 1, 1, 7, 6, 1, 2, 1, 2, 3, 4, 5, 5, 3, 3, 5, 7, 4, 7, 2, 6, 4, 3, 6, 2, 3, 7, 2, 4, 6]；此前結果 in_progress。
- **輸入**：小華 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O52","gameId":"原棋局 ID","turnNumber":42,"columnNumber":6}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`，再由對手 sync 讀結果。
- **預期輸出**：200；status=finished、game.result=draw、winnerMemberId 等於 null；moveCount=42；currentMemberId、turnNumber 等於 null；持久化與對手所見同結果。
- **必須不變**：前面已確認棋步等於前提。
- **預期 Red**：最後一手後 result 仍 in_progress 或返回其他結果。
- **需求依據**：FR-006、US1-6

#### BE-23 終局後拒絕新增棋步

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局被再落子覆蓋。
- **前置條件**：Fixture「直向七手終局」
- **輸入**：小明 POST /api/online/rooms/{roomId}/moves，{"operationId":"O8","gameId":"原棋局 ID","turnNumber":8,"columnNumber":3}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：七手棋步與小明 connect_four 勝方等於原值。
- **預期 Red**：200 且有第 8 手。
- **需求依據**：FR-005、FR-016、US1-5

#### BE-24 有人離開時清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止等候房補位後沿用舊準備。
- **前置條件**：Fixture「雙席等候房」，小明按前例以 O4 準備。
- **輸入**：小華送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O45"}。在首讀後，小美以合法憑證和 O46 加入原房碼。
- **觀測通道**：HTTP 離開與加入回應，離開後先讀 members(roomId)。
- **預期輸出**：離開 200；離開後的第一份 members 恰為小明且 ready=false。隨後小美加入 201，回原房、取得原黃席，game=null。
- **必須不變**：小明原座位、房間、房碼等於原值。
- **預期 Red**：首讀小明 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-25 最後一人離開使原房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止空房的已用房碼重新入房。
- **前置條件**：Fixture「小明單席房」
- **輸入**：小明送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O45"}；小美送 O46、原碼與暱稱小美加入。
- **觀測通道**：離開及加入 HTTP 回應；members(roomId)。
- **預期輸出**：離開 200；加入 404 ROOM_NOT_FOUND；members 為空。
- **必須不變**：無。離開前唯一席位應被釋放。
- **預期 Red**：小美 201 且取得舊房席位。
- **需求依據**：FR-007、FR-002、US1-2、US1-7

#### FE-01 雙頁從建房到七手直勝

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單、等候、棋盤
- **意圖**：防止雙頁無法以同一局完成七手直連四。
- **前置條件**：環境段「雙頁」，先手固定小明。
- **輸入**：
  1. 小明按「線上雙人」，填暱稱小明，按「建立房間」；小華以獨立頁面進入，填入該房碼和小華，按「加入房間」。
  2. 雙方各按「準備」。
  3. 小明按第 1 欄；等小華可見新回合，再由雙方按欄 2、1、2、1、2、1 至七手。
- **觀測通道**：兩頁的房間、座位、手數、回合、棋盤和終局文字；同一單調時計記錄第一手成功 HTTP 回應與小華可見新棋步及回合。
- **預期輸出**：
  1. 雙頁房碼相同，紅席小明、黃席小華。
  2. 雙頁空盤且輪小明，只有小明能落子。
  3. 小華在第一手 HTTP 成功後 2 秒內看到第 1 欄底格紅棋、第 1 手及「輪到你了」。雙頁終局恰七手，第 1 欄底起四紅，第 2 欄底起三黃，均顯示「小明獲勝」，各欄停用。
- **必須不變**：由開局到終局，房碼及雙席等於加入後原值。
- **預期 Red**：小華超過 2 秒仍看見空盤；或完成七手後兩頁勝方不同。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊回應不回退

- **類型**：TDD Slice
- **介面／seam**：F2／公開棋盤狀態與欄位操作
- **意圖**：防止較低房間版本覆寫最新棋盤。
- **前置條件**：環境段「前端回應順序」，同房兩席，已確認範例為小明欄 1、小華欄 2。
- **輸入**：先交付同房 revision 9 兩手完整快照，再交付同房 revision 8 一手快照，無其他回應插入。
- **觀測通道**：比較兩次交付後首個畫面狀態。
- **預期輸出**：最後仍顯示兩顆棋、2 手及小明回合。
- **必須不變**：舊回應前的棋盤、手數、當前席與可按欄等於最後可見狀態。
- **預期 Red**：掉回 1 手並亮小華回合。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人維持紅黃輪替

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單及同機棋盤
- **意圖**：防止線上入口破壞同機模式。
- **前置條件**：環境段「雙頁」的首頁，不入線上房。
- **輸入**：按「同機雙人」，紅黃各按一次第 1 欄。
- **觀測通道**：可見棋盤及回合文字。
- **預期輸出**：紅在第 1 欄最底、黃在同欄第 2 列，紅方再輪到。
- **必須不變**：第一顆紅棋不被第二手覆寫。
- **預期 Red**：第二手仍落紅棋。
- **需求依據**：FR-017、US1-8

#### FE-04 人機模式正常回交玩家

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單與人機棋盤
- **意圖**：防止新增線上入口後無法行使電腦回合。
- **前置條件**：環境段「雙頁」的首頁。
- **輸入**：按「人機對戰」，玩家按第 1 欄。
- **觀測通道**：棋盤、玩家與電腦席位、可用欄。
- **預期輸出**：電腦走棋期間欄位不可操作；完成後盤面有各一顆玩家與電腦棋，交回玩家。
- **必須不變**：玩家第 1 欄底格原值。
- **預期 Red**：玩家一手後沒有電腦棋且無法繼續。
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤使用指定配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上房與棋盤
- **意圖**：防止線上棋盤進入既有模式的外觀。
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：小明按第 1 欄，小華看到後按第 2 欄。
- **觀測通道**：棋盤與背景可見樣式及文字席位。
- **預期輸出**：背景 #0B1630，紅棋 #F76472，黃棋 #FFD15C，字體採 UI §2 的系統 sans-serif 系列。
- **必須不變**：房間及席位等於原值。
- **預期 Red**：紅黃棋的實際顯示色相同。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

- **Independent Test**：由 FE-06 驗證。

#### DB-05 資料存取獨立保存認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`leave`、`savedGame`、`members`
- **意圖**：防止離開回報成功卻未保存認輸。
- **前置條件**：Fixture「資料房一手棋」
- **輸入**：使用小明 H1/O24/Q24 於 T 呼叫 leave(R1)，不啟動 HTTP。
- **觀測通道**：立即唯讀 `OnlineRoomStore.savedGame(roomId)`，並讀 members(R1)。
- **預期輸出**：savedGame.result=resignation、勝方等於小華；有效 members 只剩小華。
- **必須不變**：既有第 1 手與小華最後在線等於原值。
- **預期 Red**：回傳確認但唯讀查詢仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-015

#### DB-06 資料續期恰在期限內

- **類型**：TDD Slice
- **介面／seam**：D3／`sync`、`members`、`savedGame`
- **意圖**：防止同步忽略期限內的原席位續期。
- **前置條件**：Fixture「資料房一手棋」
- **輸入**：小明先在 T+26 秒 sync；小華於 T+29.999999 秒以 H2 sync(R1)。
- **觀測通道**：唯讀 `OnlineRoomStore.members(roomId)`及 savedGame(R1)，本次 sync 回傳。
- **預期輸出**：小華席位仍為 A2、最後在線等於 T+29.999999 秒；房 playing；棋局仍 in_progress。
- **必須不變**：小明最後在線等於 T+26 秒，棋步為原一手。
- **預期 Red**：小華時間仍等於 T，或房尚 paused。
- **需求依據**：FR-010、FR-011、FR-015

#### DB-07 資料同步處理正好到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`sync`、`members`、`savedGame`
- **意圖**：防止逾期同步先更新時間而撤銷應保存的裁定。
- **前置條件**：Fixture「資料房一手棋」
- **輸入**：小明在 T+26 秒 sync；小華分別在 T+30 秒及 T+30.000001 秒以 H2 sync(R1)；每組獨立。
- **觀測通道**：立即唯讀 `OnlineRoomStore.savedGame(roomId)`，再讀 members(R1)，不先同步。
- **預期輸出**：savedGame.result=timeout、winner=A1。
- **必須不變**：小明最後在線 T+26 秒、小華最後在線 T，棋步仍是已確定的一手。
- **預期 Red**：逾期小華時間更新，savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015

#### DB-08 資料定時評估獨立完成裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`assessRooms`、`savedGame`、`members`
- **意圖**：防止需等下一次客戶端同步才保存雙方逾期裁定。
- **前置條件**：Fixture「資料房一手棋」
- **輸入**：兩席最後在線 T；只執行 assessRooms(時鐘 T+30 秒)。
- **觀測通道**：立即唯讀 `OnlineRoomStore.savedGame(roomId)`；再以 members(R1) 首讀雙席時間。
- **預期輸出**：savedGame.result=void，winner=null。
- **必須不變**：棋步一手、兩席最後在線仍 T。
- **預期 Red**：直接讀到 in_progress。
- **需求依據**：FR-010、FR-015

#### DB-09 在線席同步保存對手逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止在線一方同步只回快照而漏寫本房逾時。
- **前置條件**：Fixture「在線對手期限資料房」；資料庫獨立且 HTTP 未啟動。
- **輸入**：小明於 T+30 秒以 H1 和固定當下時間的 Clock 呼叫 sync(R1, H1, Clock)。
- **觀測通道**：目標呼叫完成後，立即透過另一連線以 `savedGame(R1)` 首讀裁定及棋步，再以 `members(R1)` 首讀有效席與最後在線；若回傳房間，讀回傳狀態。
- **預期輸出**：首次 savedGame 為 timeout，winner=A1。
- **必須不變**：小華的有效席位、最後在線 T 及原一手。
- **預期 Red**：回應已完成卻首讀 in_progress。
- **需求依據**：FR-010、FR-015

#### DB-10 逾期席同步維持等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止逾期席同步造成提前裁定。
- **前置條件**：Fixture「離線對手期限資料房」；資料庫獨立且 HTTP 未啟動。
- **輸入**：小華於 T+30 秒以 H2 和固定當下時間的 Clock 呼叫 sync(R1, H2, Clock)。
- **觀測通道**：目標呼叫完成後，立即透過另一連線以 `savedGame(R1)` 首讀裁定及棋步，再以 `members(R1)` 首讀有效席與最後在線；若回傳房間，讀回傳狀態。
- **預期輸出**：savedGame 為 in_progress、winner=null；房間狀態的 HTTP 觀測見 BE-35。
- **必須不變**：兩席有效身分、時間 T+10/T、原一手。
- **預期 Red**：首讀 timeout 且勝方為小明。
- **需求依據**：FR-010、FR-015

#### DB-11 仍具資格的離線席返回並保存逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止可返回原席成功卻漏寫對手逾時。
- **前置條件**：Fixture「離線對手期限資料房」；資料庫獨立且 HTTP 未啟動。
- **輸入**：小明於 T+30 秒以 H1 和固定當下時間的 Clock 呼叫 sync(R1, H1, Clock)。
- **觀測通道**：目標呼叫完成後，立即透過另一連線以 `savedGame(R1)` 首讀裁定及棋步，再以 `members(R1)` 首讀有效席與最後在線；若回傳房間，讀回傳狀態。
- **預期輸出**：首次 savedGame 為 timeout、winner=A1。
- **必須不變**：小華的有效席位、最後在線 T 及原一手。
- **預期 Red**：同步完成但首讀 in_progress。
- **需求依據**：FR-010、FR-015

#### DB-12 雙方到期時同步保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止已逾期席同步漏存雙方到期的作廢。
- **前置條件**：Fixture「離線對手期限資料房」；資料庫獨立且 HTTP 未啟動。
- **輸入**：小明於 T+40 秒以 H1 和固定當下時間的 Clock 呼叫 sync(R1, H1, Clock)。
- **觀測通道**：目標呼叫完成後，立即透過另一連線以 `savedGame(R1)` 首讀裁定及棋步，再以 `members(R1)` 首讀有效席與最後在線；若回傳房間，讀回傳狀態。
- **預期輸出**：首次 savedGame 為 void、winner=null。
- **必須不變**：兩席有效身分、時間 T+10/T、原一手。
- **預期 Red**：呼叫已完成但首讀 in_progress。
- **需求依據**：FR-010、FR-015

#### DB-13 逾時邊界的落子拒絕仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止落子拒絕交易漏寫同一房逾時結果。
- **前置條件**：在線和離線分別使用 Fixture「在線對手期限資料房」「離線對手期限資料房」，各組 HTTP 未啟動。
- **輸入**：在線房各重建一份給小明、小華當前手兩組，T+30 分別以 H1、H2 呼叫 play(R1, 原席摘要, O26, Q26, 原棋局 ID, 2, 3, T+30 秒)。離線房固定小明下第 2 手，待 T+40 秒兩席都達期限，由小明以 H1、O27、Q27 送相同局手欄。
- **觀測通道**：目標呼叫完成後，立即透過另一連線以 `savedGame(R1)` 首讀裁定及棋步，再以 `members(R1)` 首讀有效席與最後在線；若回傳房間，讀回傳狀態。
- **預期輸出**：三組都沒有第 2 手。在線兩組 savedGame 首讀 timeout、winner=A1。雙席到期組首讀 void、winner=null。
- **必須不變**：各組兩席有效身分和最後在線，及原一手。
- **預期 Red**：拒絕落子卻首讀 in_progress。
- **需求依據**：FR-005、FR-010、FR-015

#### DB-14 離開前確定在線席逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止離開交易改寫本應先完成的逾時結果。
- **前置條件**：使用 Fixture「在線對手期限資料房」或「離線對手期限資料房」建立各組，且 HTTP 未啟動。
- **輸入**：在線資料房分別於 T+30 秒以 H1、H2、O26、Q26、固定當下時間的 Clock 呼叫 leave(R1, 原操作者摘要, O26, Q26, Clock)。離線資料房於 T+40 秒以 H1、O27、Q27 和當下的 Clock 呼叫 leave。
- **觀測通道**：目標呼叫完成後，立即透過另一連線以 `savedGame(R1)` 首讀裁定及棋步，再以 `members(R1)` 首讀有效席與最後在線；若回傳房間，讀回傳狀態。
- **預期輸出**：在線兩組首次 savedGame 為 timeout、winner=A1。小明組有效席只有小華，小華組仍保有雙席。雙席到期組首讀 void、winner=null，有效席仍為雙席。
- **必須不變**：三組保留小華身分、最後在線 T 和原一手。小華組與雙席到期組也保留小明身分及各自的最後在線。
- **預期 Red**：首讀為 resignation 小華勝，或拒絕後仍是 in_progress。
- **需求依據**：FR-008、FR-010、FR-015

#### DB-15 具資格離線席離開判認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止把仍有資格的離線席離開當成返回。
- **前置條件**：Fixture「離線對手期限資料房」；資料庫獨立且 HTTP 未啟動。
- **輸入**：小明於 T+30 秒以 H1、O26、Q26 和固定當下時間的 Clock 呼叫 leave(R1, H1, O26, Q26, Clock)。
- **觀測通道**：目標呼叫完成後，立即透過另一連線以 `savedGame(R1)` 首讀裁定及棋步，再以 `members(R1)` 首讀有效席與最後在線；若回傳房間，讀回傳狀態。
- **預期輸出**：首次 savedGame 為 resignation、winner=A2，有效席只有小華。
- **必須不變**：小華身分及最後在線 T、原一手。
- **預期 Red**：首讀為 timeout 小明勝。
- **需求依據**：FR-008、FR-010、FR-015

#### BE-26 主動離開立即確定認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止有效主動離開未給對手勝。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：小明於 T 送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O24"}，首讀完成後以同憑證同 O24 重送。
- **觀測通道**：立即唯讀 `OnlineRoomStore.savedGame(roomId)`；HTTP 原回應與重送收據；小華最後才同步。
- **預期輸出**：200；已保存 resignation、小華勝；重送回原收據且 room=null；小華同步看到 finished。
- **必須不變**：原棋步、第二次離開前的終局結果等於首次確認。
- **預期 Red**：原回應成功但首讀無勝方，或重送改判。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-27 5 秒界線前的在線判定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 5 秒界線前使用錯誤的在線狀態。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：兩席最後在線 T，小明在 T+4.999999 秒送 POST /api/online/rooms/{roomId}/sync。
- **觀測通道**：HTTP 回應及唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：200；status=playing；小華 presence=online。
- **必須不變**：棋步、棋局結果、小華最後在線 T 等於原值。
- **預期 Red**：小華 presence 顯示相反邊界判斷。
- **需求依據**：FR-009、US2-2

#### BE-28 5 秒恰門檻的在線判定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 5 秒恰門檻使用錯誤的在線狀態。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：兩席最後在線 T，小明在 T+5 秒送 POST /api/online/rooms/{roomId}/sync。
- **觀測通道**：HTTP 回應及唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：200；status=paused；小華 presence=away。
- **必須不變**：棋步、棋局結果、小華最後在線 T 等於原值。
- **預期 Red**：小華 presence 顯示相反邊界判斷。
- **需求依據**：FR-009、US2-2

#### BE-29 5 秒界線後的在線判定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 5 秒界線後使用錯誤的在線狀態。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：兩席最後在線 T，小明在 T+5.000001 秒送 POST /api/online/rooms/{roomId}/sync。
- **觀測通道**：HTTP 回應及唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：200；status=paused；小華 presence=away。
- **必須不變**：棋步、棋局結果、小華最後在線 T 等於原值。
- **預期 Red**：小華 presence 顯示相反邊界判斷。
- **需求依據**：FR-009、US2-2

#### BE-30 有效當前席暫停時不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止在線當前席在對手暫離時仍可行棋。
- **前置條件**：Fixture「小明當前的一手棋」；在 T+5 秒使小明同步，小華不再同步。
- **輸入**：小明送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O25","gameId":"原棋局 ID","turnNumber":2,"columnNumber":3}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`與 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：409 GAME_PAUSED。
- **必須不變**：第 1 手與結果等於原值；小明最後在線 T+5、小華 T。
- **預期 Red**：200 且出現第 2 手。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-31 重啟後期限內同憑證恢復

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟使原授權或已確認盤面遺失。
- **前置條件**：Fixture「在線一手棋」，兩席最後在線 T。
- **輸入**：停止 HTTP，保留原 MySQL。T+3 秒重啟；小華用原分頁憑證 POST /api/online/rooms/{roomId}/sync。
- **觀測通道**：重啟後先用 savedGame(roomId) 只讀，再讀第一次 HTTP 回應。
- **預期輸出**：savedGame 有原一手；HTTP 200；原 room ID、座位、game.id、turnNumber=2、小華回合、moveCount=1 和原盤。
- **必須不變**：小明席位、最後在線 T 及棋局 in_progress 等於重啟前。
- **預期 Red**：403 或回傳 moveCount=0。
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### BE-32 原房碼不能接管仍保留的原席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外持碼訪客接管離線席。
- **前置條件**：Fixture「在線一手棋」，小華離線 10 秒仍未逾期，小明在第 9 秒才同步。
- **輸入**：小美用獨立憑證與原房碼加入，再用自己的憑證同步。
- **觀測通道**：HTTP 回應及唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：加入回 409 拒絕；同步回 403 ROOM_FORBIDDEN；兩份回應均沒有房內快照。
- **必須不變**：小華的席與最後在線 T 等於原值。
- **預期 Red**：小美拿到原小華席位或同步讀到原棋局。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-33 逾期小華同步後的期限結果

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 逾期小華 在 T+30 秒同步時得到錯誤裁定。
- **前置條件**：Fixture「在線對手期限房」
- **輸入**：逾期小華在 T+30 秒送 POST /api/online/rooms/{roomId}/sync；送出前不另做同步。
- **觀測通道**：目標 HTTP 回應；隨即依期限候選表以 savedGame、members 唯讀首讀。不得再同步後才取證。
- **預期輸出**：200；finished，canAct=false、timeout，勝方小明；savedGame 首讀同裁定。
- **必須不變**：兩席有效身分、小華最後在線 T、小明最後在線 T+26 秒及原棋步。
- **預期 Red**：小華更換最後在線時間或沒有 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-34 在線小明同步後的期限結果

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 在線小明 在 T+30 秒同步時得到錯誤裁定。
- **前置條件**：Fixture「在線對手期限房」
- **輸入**：在線小明在 T+30 秒送 POST /api/online/rooms/{roomId}/sync；送出前不另做同步。
- **觀測通道**：目標 HTTP 回應；隨即依期限候選表以 savedGame、members 唯讀首讀。不得再同步後才取證。
- **預期輸出**：200；finished，timeout，勝方小明；savedGame 首讀同裁定。
- **必須不變**：小華最後在線 T；原棋步等於操作前。
- **預期 Red**：狀態仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-35 逾期小華同步後的期限結果

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 逾期小華 在 T+30 秒同步時得到錯誤裁定。
- **前置條件**：Fixture「離線對手期限房」
- **輸入**：逾期小華在 T+30 秒送 POST /api/online/rooms/{roomId}/sync；送出前不另做同步。
- **觀測通道**：目標 HTTP 回應；隨即依期限候選表以 savedGame、members 唯讀首讀。不得再同步後才取證。
- **預期輸出**：200；paused，canAct=false、in_progress；savedGame 首讀無勝方。
- **必須不變**：兩席最後在線 T、T+10；原棋步等於操作前。
- **預期 Red**：小華被認定返場，或把小明提前判贏。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-36 仍具資格小明同步後的期限結果

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 仍具資格小明 在 T+30 秒同步時得到錯誤裁定。
- **前置條件**：Fixture「離線對手期限房」
- **輸入**：仍具資格小明在 T+30 秒送 POST /api/online/rooms/{roomId}/sync；送出前不另做同步。
- **觀測通道**：目標 HTTP 回應；隨即依期限候選表以 savedGame、members 唯讀首讀。不得再同步後才取證。
- **預期輸出**：200、status=finished、game.result=timeout、game.winnerMemberId=小明；savedGame 首讀同裁定。此次同步成功讓同一原席返回，沒有用另一次同步代替。
- **必須不變**：小華最後在線 T；原棋步等於操作前。
- **預期 Red**：同步後仍等待或改為作廢。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-37 逾期小明同步後的期限結果

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 逾期小明 在 T+40 秒同步時得到錯誤裁定。
- **前置條件**：Fixture「離線對手期限房」
- **輸入**：逾期小明在 T+40 秒送 POST /api/online/rooms/{roomId}/sync；送出前不另做同步。
- **觀測通道**：目標 HTTP 回應；隨即依期限候選表以 savedGame、members 唯讀首讀。不得再同步後才取證。
- **預期輸出**：200；finished，canAct=false、void、勝方 null；savedGame 首讀同裁定。
- **必須不變**：兩席最後在線 T、T+10；原棋步等於操作前。
- **預期 Red**：回傳 timeout 且有勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-38 在線小明在 在線對手期限房的落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 在線小明 在期限生效時的落子忽略應有裁定。
- **前置條件**：Fixture「在線對手期限房」，當前玩家為小明，形成方式依 fixture 的對應分支。
- **輸入**：在線小明在 T+30 秒送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O26","gameId":"原棋局 ID","turnNumber":2,"columnNumber":3}；之前沒有額外同步。
- **觀測通道**：目標 HTTP 回應；隨即從另一連線以 `OnlineRoomStore.savedGame(roomId)` 唯讀棋步、結果和勝方，再以 `OnlineRoomStore.members(roomId)` 唯讀有效席與在線時間。期間沒有其他客戶端讀寫。
- **預期輸出**：拒絕合法欄位的落子；savedGame 首讀 timeout、小明勝。合約沒有指定已暫停而本次處理成終局時的錯誤碼優先序。
- **必須不變**：步序與兩席時間等於操作前。
- **預期 Red**：只回拒絕但仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-39 逾期小華在 在線對手期限房的落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 逾期小華 在期限生效時的落子忽略應有裁定。
- **前置條件**：Fixture「在線對手期限房」，當前玩家為小華，形成方式依 fixture 的對應分支。
- **輸入**：逾期小華在 T+30 秒送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O26","gameId":"原棋局 ID","turnNumber":2,"columnNumber":3}；之前沒有額外同步。
- **觀測通道**：目標 HTTP 回應；隨即從另一連線以 `OnlineRoomStore.savedGame(roomId)` 唯讀棋步、結果和勝方，再以 `OnlineRoomStore.members(roomId)` 唯讀有效席與在線時間。期間沒有其他客戶端讀寫。
- **預期輸出**：403 RECONNECT_EXPIRED；錯誤回應只斷言錯誤格式；savedGame 首讀 timeout、小明勝。
- **必須不變**：步序與兩席時間等於操作前。
- **預期 Red**：錯把小華落子當成返回或仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-40 在線小明在 在線對手期限房的離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 在線小明 在期限生效時的離開忽略應有裁定。
- **前置條件**：Fixture「在線對手期限房」。
- **輸入**：在線小明在 T+30 秒送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O26"}；之前沒有額外同步。
- **觀測通道**：目標 HTTP 回應；隨即從另一連線以 `OnlineRoomStore.savedGame(roomId)` 唯讀棋步、結果和勝方，再以 `OnlineRoomStore.members(roomId)` 唯讀有效席與在線時間。期間沒有其他客戶端讀寫。
- **預期輸出**：HTTP 200；savedGame 首讀為 timeout 小明勝；有效 members 只剩小華。
- **必須不變**：原棋步及小華有效席位、最後在線 T 仍在。
- **預期 Red**：錯判小華 resignation 勝。
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### BE-41 逾期小華在 在線對手期限房的離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 逾期小華 在期限生效時的離開忽略應有裁定。
- **前置條件**：Fixture「在線對手期限房」。
- **輸入**：逾期小華在 T+30 秒送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O26"}；之前沒有額外同步。
- **觀測通道**：目標 HTTP 回應；隨即從另一連線以 `OnlineRoomStore.savedGame(roomId)` 唯讀棋步、結果和勝方，再以 `OnlineRoomStore.members(roomId)` 唯讀有效席與在線時間。期間沒有其他客戶端讀寫。
- **預期輸出**：403 RECONNECT_EXPIRED；錯誤回應只斷言錯誤格式；savedGame 首讀 timeout、小明勝。
- **必須不變**：席位、棋步與兩席時間等於操作前。
- **預期 Red**：錯誤釋放小華席位或仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### BE-42 有資格但離線的小明在 離線對手期限房的落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 有資格但離線的小明 在期限生效時的落子忽略應有裁定。
- **前置條件**：Fixture「離線對手期限房」，當前玩家為小明，形成方式依 fixture 的對應分支。
- **輸入**：有資格但離線的小明在 T+30 秒送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O26","gameId":"原棋局 ID","turnNumber":2,"columnNumber":3}；之前沒有額外同步。
- **觀測通道**：目標 HTTP 回應；隨即從另一連線以 `OnlineRoomStore.savedGame(roomId)` 唯讀棋步、結果和勝方，再以 `OnlineRoomStore.members(roomId)` 唯讀有效席與在線時間。期間沒有其他客戶端讀寫。
- **預期輸出**：409 GAME_PAUSED；savedGame 首讀 in_progress、無勝方。
- **必須不變**：步序與兩席時間等於操作前。
- **預期 Red**：小明被當作返回，或被判贏。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-43 逾期小華在 離線對手期限房的落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 逾期小華 在期限生效時的落子忽略應有裁定。
- **前置條件**：Fixture「離線對手期限房」，當前玩家為小華，形成方式依 fixture 的對應分支。
- **輸入**：逾期小華在 T+30 秒送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O26","gameId":"原棋局 ID","turnNumber":2,"columnNumber":3}；之前沒有額外同步。
- **觀測通道**：目標 HTTP 回應；隨即從另一連線以 `OnlineRoomStore.savedGame(roomId)` 唯讀棋步、結果和勝方，再以 `OnlineRoomStore.members(roomId)` 唯讀有效席與在線時間。期間沒有其他客戶端讀寫。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 首讀 in_progress、無勝方。
- **必須不變**：步序與兩席時間等於操作前。
- **預期 Red**：小華被當作返回，或被接受落子。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-44 有資格但離線的小明在 離線對手期限房的離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 有資格但離線的小明 在期限生效時的離開忽略應有裁定。
- **前置條件**：Fixture「離線對手期限房」。
- **輸入**：有資格但離線的小明在 T+30 秒送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O26"}；之前沒有額外同步。
- **觀測通道**：目標 HTTP 回應；隨即從另一連線以 `OnlineRoomStore.savedGame(roomId)` 唯讀棋步、結果和勝方，再以 `OnlineRoomStore.members(roomId)` 唯讀有效席與在線時間。期間沒有其他客戶端讀寫。
- **預期輸出**：HTTP 200；savedGame 首讀為 resignation 小華勝；有效 members 只剩小華。
- **必須不變**：原棋步及小華有效席位、最後在線 T 仍在。
- **預期 Red**：把小明當作返回並判小明 timeout 勝。
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### BE-45 逾期小華在 離線對手期限房的離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 逾期小華 在期限生效時的離開忽略應有裁定。
- **前置條件**：Fixture「離線對手期限房」。
- **輸入**：逾期小華在 T+30 秒送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O26"}；之前沒有額外同步。
- **觀測通道**：目標 HTTP 回應；隨即從另一連線以 `OnlineRoomStore.savedGame(roomId)` 唯讀棋步、結果和勝方，再以 `OnlineRoomStore.members(roomId)` 唯讀有效席與在線時間。期間沒有其他客戶端讀寫。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 首讀 in_progress、無勝方。
- **必須不變**：席位、棋步與兩席時間等於操作前。
- **預期 Red**：錯判小明 resignation 勝或將小華續期。
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### BE-46 逾期原席同步不能覆蓋確定終局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止返回改寫已保存結果。
- **前置條件**：Fixture「直向七手終局」，兩席最後在線 T。
- **輸入**：小華於 T+45 秒送 POST /api/online/rooms/{roomId}/sync。
- **觀測通道**：HTTP 回應及 立即唯讀 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：仍為 connect_four，小明勝，finished。
- **必須不變**：原七手、勝方、盤面與棋局識別等於原值。
- **預期 Red**：勝方改為 timeout 或結果變 void。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-47 雙席到期時拒絕落子並呈現作廢

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止第二席也到期時拒絕落子卻未有作廢結果。
- **前置條件**：Fixture「離線對手期限房」，採小明是原當前玩家的分支。小華最後在線 T、小明 T+10 秒，原一手已保存。推進至 T+40 秒，目標請求前不另外同步。
- **輸入**：小明用原憑證在 T+40 秒送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O27","gameId":"原棋局 ID","turnNumber":2,"columnNumber":3}。
- **觀測通道**：目標 HTTP 回應；隨即以 savedGame(roomId)、members(roomId) 唯讀，無其他客戶端讀寫。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 首讀 void、無勝方。
- **必須不變**：兩席身分、最後在線 T+10/T、原一手。
- **預期 Red**：403 RECONNECT_EXPIRED 但保存棋局仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### BE-48 雙席到期時拒絕離開並呈現作廢

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止第二席到期時將過期離開判成認輸。
- **前置條件**：Fixture「離線對手期限房」，採小明是原當前玩家的分支。小華最後在線 T、小明 T+10 秒，原一手已保存。推進至 T+40 秒，目標請求前不另外同步。
- **輸入**：小明用原憑證在 T+40 秒送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O27"}。
- **觀測通道**：目標 HTTP 回應；隨即以 savedGame(roomId)、members(roomId) 唯讀，無其他客戶端讀寫。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 首讀 void、無勝方。
- **必須不變**：兩席身分、最後在線 T+10/T、原一手。
- **預期 Red**：保存結果為 resignation 且有效席只剩小華。
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### FE-06 斷線前一步、原位恢復與期限屆滿

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／雙頁棋盤及重整
- **意圖**：防止離線後的頁面無法正確分辨續局及逾期。
- **前置條件**：Fixture「雙頁一手棋」。每個分支獨立建立一局，並在仍固定 T 時將小華的最後一次同步確認完成。
- **輸入**：
  1. 兩頁看見一手後令小華分頁離線，並在 T+5 秒交付小明同步；觀察小明棋盤。
  2. 第一房讓小明同步至 T+26 秒，暫停其他不在案例中的同步；小華於 T+29 秒解除隔離並在原頁重整。
  3. 第二房讓小明同步至 T+26 秒，小華保持隔離；T+30 秒交付小明同步後先讀結果，再讓小華恢復連線並在原頁重整。
- **觀測通道**：雙頁棋盤、提示、原位識別、HTTP 同步快照。
- **預期輸出**：
  1. 小明見「等待重連」，棋盤留一手且欄位停用。
  2. 小華回到原席，雙頁一手相同並恢復小華回合。
  3. 小明見「小明獲勝。對手重連已逾時」且欄位停用，小華只讀到相同結果並不能落子。
- **必須不變**：每房第 1 手與原棋步位置、棋局識別等於斷線前。
- **預期 Red**：原頁重整換席，或逾期頁面可落子。
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-07 認輸後對手鎖定棋盤

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間與棋盤
- **意圖**：防止認輸後對手不能看到勝負。
- **前置條件**：Fixture「雙頁一手棋」
- **輸入**：小明在原頁點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華的棋盤與終局訊息。
- **預期輸出**：顯示「小華獲勝。小明已認輸」，各欄不可按。
- **必須不變**：原一手盤面等於認輸前。
- **預期 Red**：停留在對局且仍可按欄。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

- **Independent Test**：由 FE-08 驗證。

#### BE-49 兩位席位按序交換訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房內兩席讀到不同已確認訊息順序。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：小明 POST /api/online/rooms/{roomId}/messages，{"operationId":"O30","messageText":"你好"}；確認後小華 POST /api/online/rooms/{roomId}/messages，{"operationId":"O31","messageText":"將軍"}，兩人各 GET /api/online/rooms/{roomId}/messages。
- **觀測通道**：兩份收據及其房間快照、兩個 GET；再以 savedGame 唯讀結果及棋步。
- **預期輸出**：兩次 POST 200；兩份 GET 200 且恰為 (1,小明,你好)、(2,小華,將軍)，發訊者 ID 等於原席位；快照棋盤和回合等於原值。
- **必須不變**：棋步、結果、輪替等於傳送前。
- **預期 Red**：兩份 GET 回傳文字相同但順序相反。
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-50 等候的原席可送訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止有權會員在等候被禁止聊天。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小明 POST /api/online/rooms/{roomId}/messages，{"operationId":"O30","messageText":"你好"}。
- **觀測通道**：POST 收據與唯讀 GET。
- **預期輸出**：200 且只有 (1,小明,你好)。
- **必須不變**：原棋局狀態等於發送前。
- **預期 Red**：對原席回 403。
- **需求依據**：FR-012

#### BE-51 終局的原席可送訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止有權會員在終局被禁止聊天。
- **前置條件**：Fixture「直向七手終局」
- **輸入**：小明 POST /api/online/rooms/{roomId}/messages，{"operationId":"O30","messageText":"你好"}。
- **觀測通道**：POST 收據與唯讀 GET。
- **預期輸出**：200 且只有 (1,小明,你好)。
- **必須不變**：原棋局狀態等於發送前。
- **預期 Red**：對原席回 403。
- **需求依據**：FR-012

#### BE-52 空白的訊息驗證

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 空白 的訊息得到錯誤資格判定。
- **前置條件**：Fixture「兩則房內訊息」
- **輸入**：小華 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":"  "}。
- **觀測通道**：POST HTTP 回應及原成員立即 GET。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：既有兩則原文、順序與發訊者等於操作前。
- **預期 Red**：200 又新增一則空白。
- **需求依據**：FR-013、US3-2

#### BE-53 99 碼位的訊息驗證

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 99 碼位 的訊息得到錯誤資格判定。
- **前置條件**：Fixture「兩則房內訊息」
- **輸入**：小華 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":99 個「好」組成的字串}。
- **觀測通道**：POST HTTP 回應及原成員立即 GET。
- **預期輸出**：200；兩則既有訊息之後恰新增一則，原文與輸入逐碼位相同，共 99 個碼位。
- **必須不變**：既有兩則原文、順序與發訊者等於操作前。
- **預期 Red**：400 MESSAGE_TOO_LONG。
- **需求依據**：FR-013、US3-2

#### BE-54 100 碼位的訊息驗證

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 100 碼位 的訊息得到錯誤資格判定。
- **前置條件**：Fixture「兩則房內訊息」
- **輸入**：小華 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":100 個「😀」組成的字串}。
- **觀測通道**：POST HTTP 回應及原成員立即 GET。
- **預期輸出**：200；兩則既有訊息之後恰新增一則，原文與輸入逐碼位相同，共 100 個碼位。
- **必須不變**：既有兩則原文、順序與發訊者等於操作前。
- **預期 Red**：400 MESSAGE_TOO_LONG。
- **需求依據**：FR-013、US3-2

#### BE-55 101 碼位的訊息驗證

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 101 碼位 的訊息得到錯誤資格判定。
- **前置條件**：Fixture「兩則房內訊息」
- **輸入**：小華 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":101 個「好」組成的字串}。
- **觀測通道**：POST HTTP 回應及原成員立即 GET。
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：既有兩則原文、順序與發訊者等於操作前。
- **預期 Red**：200 且新增第 3 則。
- **需求依據**：FR-013、US3-2

#### BE-56 房外禁止讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客讀取房內訊息。
- **前置條件**：Fixture「兩則房內訊息」
- **輸入**：房外小美用獨立憑證及該房識別送 GET /api/online/rooms/{roomId}/messages。
- **觀測通道**：小美 HTTP 回應，後由小明唯讀 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；整份回應不含兩筆房內訊息或會員快照。
- **必須不變**：既有兩則、發訊者與順序等於操作前。
- **預期 Red**：200 且小美讀到原文或列表出現外部訊息。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-57 房外禁止寫入訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客寫入房內訊息。
- **前置條件**：Fixture「兩則房內訊息」
- **輸入**：房外小美用獨立憑證及該房識別送 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":"外部"}。
- **觀測通道**：小美 HTTP 回應，後由小明唯讀 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；整份回應不含兩筆房內訊息或會員快照。
- **必須不變**：既有兩則、發訊者與順序等於操作前。
- **預期 Red**：小美雖收到拒絕，原成員再讀仍見第 3 則「外部」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-58 聊天重送只保留一個序號

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止同一訊息重送被保存為另一則。
- **前置條件**：Fixture「兩則房內訊息」
- **輸入**：小明以同憑證和 O32 同時送兩次 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":"收到"}。
- **觀測通道**：兩份收據及小華 GET。
- **預期輸出**：兩份收據有相同的 sequenceNumber=3；GET 恰三則，第 3 則「收到」僅一次。
- **必須不變**：前兩則順序、暱稱、發訊者與原文等於原值。
- **預期 Red**：兩份收據分別為第 3 和第 4 則。
- **需求依據**：FR-016

#### BE-59 兩席並發訊息保留一致總序

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止不同發訊者同時寫入共用同一序號。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：小明和小華分別並發 POST /api/online/rooms/{roomId}/messages，{"operationId":"O30","messageText":"你好"} 及 POST /api/online/rooms/{roomId}/messages，{"operationId":"O31","messageText":"將軍"}。
- **觀測通道**：兩份 POST 收據；待兩操作完成，兩席各 GET。
- **預期輸出**：兩份收據的序號恰為 1、2；各列表按序相同，包含兩則原文與各自發訊者。
- **必須不變**：棋步、結果、回合等於操作前。
- **預期 Red**：同序號或兩個列表無法同時看到兩則。
- **需求依據**：FR-012、FR-016

#### BE-60 在線小明在 在線對手期限房發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止 在線小明 的發訊改變應有的期限處理。
- **前置條件**：Fixture「在線對手期限房」
- **輸入**：在線小明 在 T+30 秒送 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":"你好"}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`、唯讀 `OnlineRoomStore.members(roomId)`、成員唯讀 GET。
- **預期輸出**：HTTP 200，room.status=finished、room.game.result=timeout、勝方小明；savedGame 首讀同裁定，GET 恰 (1,小明,你好)。
- **必須不變**：兩席時間與棋步等於操作前。
- **預期 Red**：只追加訊息，savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-61 逾期小華在 在線對手期限房發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止 逾期小華 的發訊改變應有的期限處理。
- **前置條件**：Fixture「在線對手期限房」
- **輸入**：逾期小華 在 T+30 秒送 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":"你好"}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`、唯讀 `OnlineRoomStore.members(roomId)`、成員唯讀 GET。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；savedGame 首讀 timeout、小明勝；原成員 GET 空列表。
- **必須不變**：兩席時間、棋步及空列表等於操作前。
- **預期 Red**：拒送卻未保存 timeout，或新增訊息。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-62 有資格但離線的小明在 離線對手期限房發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止 有資格但離線的小明 的發訊改變應有的期限處理。
- **前置條件**：Fixture「離線對手期限房」
- **輸入**：有資格但離線的小明 在 T+30 秒送 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":"你好"}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`、唯讀 `OnlineRoomStore.members(roomId)`、成員唯讀 GET。
- **預期輸出**：HTTP 200，room.status=paused、room.game.result=in_progress、勝方 null；savedGame 首讀無勝方，原成員 GET 恰 (1,小明,你好)。
- **必須不變**：兩席時間與棋步等於操作前。
- **預期 Red**：聊天令小明被判 timeout 勝或把小明續期。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-63 逾期小華在 離線對手期限房發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止 逾期小華 的發訊改變應有的期限處理。
- **前置條件**：Fixture「離線對手期限房」
- **輸入**：逾期小華 在 T+30 秒送 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":"你好"}。
- **觀測通道**：HTTP 回應；立即唯讀 `OnlineRoomStore.savedGame(roomId)`、唯讀 `OnlineRoomStore.members(roomId)`、成員唯讀 GET。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；savedGame 首讀 in_progress、無勝方；原成員小明 GET 空列表。
- **必須不變**：兩席時間、棋步及空列表等於操作前。
- **預期 Red**：逾期小華仍成功送出或被續期。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-64 讀取訊息不更新最後在線

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`GET /api/online/rooms/{roomId}/messages`、`members`
- **意圖**：防止唯讀查詢被當成返回。
- **前置條件**：Fixture「兩則房內訊息」，最後在線 T，T+10 秒時小明仍有資格。
- **輸入**：小明以原憑證 GET /api/online/rooms/{roomId}/messages。
- **觀測通道**：GET 回應，隨即唯讀 `OnlineRoomStore.members(roomId)` 與 `OnlineRoomStore.savedGame(roomId)`。期間不送同步。
- **預期輸出**：200；訊息內容、發訊者及順序等於原列表。
- **必須不變**：小明最後在線 T，兩席紀錄及棋步等於原值。
- **預期 Red**：GET 可見原列表，但小明最後在線成為 T+10 秒。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-65 服務重啟保留同房訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止服務重啟遺失已確認訊息。
- **前置條件**：Fixture「兩則房內訊息」，同一隔離 MySQL。
- **輸入**：停 HTTP 保留資料庫，T+3 秒重新啟動，小華用原憑證直接 GET /api/online/rooms/{roomId}/messages。
- **觀測通道**：重啟後首次 GET；保存棋局的唯讀查詢。
- **預期輸出**：200；恰 (1,小明,你好)、(2,小華,將軍)，由序號升序列出。
- **必須不變**：兩則發訊者與原先會員識別相同；原棋步及結果等於重啟前。
- **預期 Red**：成功回應但訊息清單為空。
- **需求依據**：FR-012、FR-015、SC-004

#### BE-66 雙席到期時拒絕發訊並呈現作廢

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止第二席到期時拒絕發訊卻未有作廢結果。
- **前置條件**：Fixture「離線對手期限房」，採小明是原當前玩家的分支。小華最後在線 T、小明 T+10 秒，原一手已保存。推進至 T+40 秒，目標請求前不另外同步。
- **輸入**：小明用原憑證在 T+40 秒送 POST /api/online/rooms/{roomId}/messages，{"operationId":"O33","messageText":"你好"}。
- **觀測通道**：目標 HTTP 回應；隨即以 savedGame(roomId)、members(roomId) 唯讀，無其他客戶端讀寫。同案非過期前先確認列表為空；若作廢後沒有可獨立讀取的合法席位，只從回應確認未給成功收據。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 首讀 void、無勝方。錯誤格式不含成功訊息收據。
- **必須不變**：兩席身分、最後在線 T+10/T、原一手。
- **預期 Red**：403 RECONNECT_EXPIRED 但保存棋局仍 in_progress。
- **需求依據**：FR-010、FR-015

#### FE-08 雙人聊天與房外隔離及重整

- **類型**：Acceptance Journey
- **介面／seam**：F4／聊天室與原分頁重整
- **意圖**：防止重整後訊息順序及原房的成員範圍改變。
- **前置條件**：Fixture「雙頁一手棋」，另開小美獨立頁面。
- **輸入**：
  1. 小明在聊天室輸入「你好」並傳送；小華讀到後輸入「將軍」並傳送。
  2. 小華重整原頁，等待復原。
  3. 小美只以房碼在外部頁面嘗試進入該房，並以自己憑證請求房內訊息。
- **觀測通道**：兩個原頁的房碼、席位、棋盤、手數、回合及聊天室；小美頁面和該憑證的 GET 回應。
- **預期輸出**：
  1. 兩頁依序顯示小明「你好」、小華「將軍」。
  2. 小華回到原位且看到相同兩則及順序，小明仍看到同一清單。
  3. 小美看見 0 則，房外 GET 拒絕且無房內資料。
- **必須不變**：原房碼、席位、第一手盤面、手數與回合等於送訊前。
- **預期 Red**：重整後聊天室空白、順序不同或小美看到「你好」。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-09 標記符號以純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室
- **意圖**：防止標記文字形成可見的格式化元素。
- **前置條件**：Fixture「雙頁一手棋」
- **輸入**：小明在聊天室輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：小華的聊天項目可見文字及結構。
- **預期輸出**：小華讀到包含左右尖括號的原字串 `<b>將軍</b>`，該訊息沒有新增 b 元素。
- **必須不變**：原棋盤、手數及回合等於傳送前。
- **預期 Red**：畫面僅顯示粗體「將軍」，沒有保留原字串。
- **需求依據**：FR-014、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機兩前景頁、無額外網路延遲，落子確認至對手畫面出現該手及新回合 ≤ 2 秒 | Acceptance Journey | FE-01 | 單次即可直接斷言，未要求比例統計。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-03、BE-04、BE-25 |
| FR-003 | US1 | DB-03、BE-07、FE-01 |
| FR-004 | US1 | BE-08、BE-09、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-04、BE-08、BE-10、BE-11、BE-12、BE-13、BE-14、BE-23、DB-13、BE-38、BE-39、BE-42、BE-43、BE-47 |
| FR-006 | US1 | BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、FE-01 |
| FR-007 | US1 | BE-24、BE-25 |
| FR-008 | US2 | DB-05、DB-14、DB-15、BE-26、BE-40、BE-41、BE-44、BE-45、BE-48、FE-07 |
| FR-009 | US2 | BE-27、BE-28、BE-29、BE-30、FE-06 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、BE-30、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48、FE-06、BE-60、BE-61、BE-62、BE-63、BE-64、BE-66 |
| FR-011 | US2 | DB-06、BE-31、BE-32、FE-06 |
| FR-012 | US3 | BE-49、BE-50、BE-51、BE-59、BE-60、BE-61、BE-62、BE-63、BE-64、BE-65、FE-08 |
| FR-013 | US3 | BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、FE-08 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、DB-04、BE-09、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、BE-31、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-47、BE-48、BE-49、BE-60、BE-61、BE-62、BE-63、BE-64、BE-65、BE-66、FE-08 |
| FR-016 | US1、US2、US3 | DB-02、DB-03、DB-04、BE-05、BE-06、BE-07、BE-15、BE-16、BE-23、BE-26、BE-32、BE-46、BE-58、BE-59 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-04、BE-16 |
| SC-004 | US2、US3 | BE-31、FE-06、BE-65、FE-08 |
| SC-005 | US3 | BE-49、BE-56、BE-57、FE-08 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-04、BE-25 |
| US1-3 | US1 | BE-07、FE-01 |
| US1-4 | US1 | BE-08、BE-09、FE-01、FE-02 |
| US1-5 | US1 | BE-10、BE-11、BE-12、BE-13、BE-14、BE-23 |
| US1-6 | US1 | BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、FE-01 |
| US1-7 | US1 | BE-24、BE-25 |
| US1-8 | US1 | FE-03、FE-04、FE-05 |
| US2-1 | US2 | BE-26、FE-07 |
| US2-2 | US2 | BE-27、BE-28、BE-29、BE-30、FE-06 |
| US2-3 | US2 | BE-31、BE-32、FE-06 |
| US2-4 | US2 | BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48、FE-06 |
| US3-1 | US3 | BE-49、FE-08 |
| US3-2 | US3 | BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、FE-08 |
| US3-3 | US3 | FE-09 |

- FR-002、FR-005、FR-007、FR-016 的確定拒絕值及多命令競爭由後端控制，畫面沒有公開入口可安排全部邊界或讀出收據。
- FR-017、FR-018、FR-014、NFR-001、SC-001、SC-002 由畫面組驗證，後端不能判定 DOM、實際雙頁流程、文字呈現或顯示延遲。SC-003 由後端組驗證，畫面停用按鈕不證明兩個同樣請求均被後端處理。
- Global FR-015/016 分配到各故事可達狀態。FR-015 在 US2 保護房間、席位、時間、棋局與裁定，在 US3 保護跨重啟的已確認訊息。FR-016 分別驗證准入／準備／落子，認輸重送及聊天操作。

## 風險與未涵蓋

- 隔離規劃根只有規格、宣告和少量參考程式；正式應用、接線、交易、測試和瀏覽器均待建置驗證。參考 Java 型別與最終 HTTP 合約有差異，HTTP 斷言依合約。
- 同步和背景定時可先確定同一裁定；直接 Store 與首次唯讀觀測可先驗證已保存結果。HTTP 能驗權限及向外結果，直接 Store 的 DB-07、DB-09～15 覆蓋各指定同步、落子與離開的首份業務資料歸因。HTTP 的定時排程與作業先後仍未證實。B4 沒有公開可隔離的發訊交易，也缺公開排程控制或獨立寫入來源證據。BE-60/59 所見 timeout 可能由排程先寫；BE-63 只能讀到無勝方與時間，缺公開催定前的唯讀房間狀態。GET 不能代替 POST。
- 合約未規定多重拒絕理由優先序，案例只固定單一錯因或斷言期限與必要業務效果。
- B3 資料錯誤回滾依 plan.md；目前沒有公開且可定位裁定保存中斷點的故障控制證據，無法安排只失敗一次且原子性可重現的整合測試。待有公開故障控制或等價錯誤證據，再驗證回滾及重試。
- UI 規劃有既有模式與可見操作證據；參考缺完整舊應用規格，無法核對人機選欄策略的細節。
