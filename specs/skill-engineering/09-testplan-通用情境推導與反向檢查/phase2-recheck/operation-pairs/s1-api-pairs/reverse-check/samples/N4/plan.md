# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[spec.md](spec.md)、[plan.md](plan.md)、[techstack.md](techstack.md)、[research.md](research.md)、[OpenAPI](contracts/openapi.yaml)、[DBML](data/data-model.dbml)、[UI 規劃](ui/plan.md) 及 [專案參考](../../reference/connect-four/backend/)。
- **不納入**：
  - 對戰技能依使用者決定排除。
  - 公開配對、會員、排行榜、線上再戰與單方重開、跨裝置接管與歷史對局清單依 spec 的首版範圍排除。FR、NFR 與 SC 編號全部配置案例。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建房、開局、落子及基礎同步建立存取與雙頁 Fixture。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 以已確認的一手驗證離線、續局和裁定。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用原房原局、原頁續接及期限前後，驗證聊天內容與不更新在線。 |

- 先以公開 Store 驗保存，接著驗 REST 整合，再以雙頁驗使用者看得到的狀態。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O1、O3、O5、§4–5 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O2、§2、§4–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O3、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot、info.description | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom、RoomSnapshot、info.description | US1、US2 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages、MessageList、info.description | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership、online_operation_receipts | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game、online_moves、online_games | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence、online_room_presence | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages、online_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、MySQL 8.4 Testcontainers，Maven verify；Store 和 REST 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 雙頁，Vite 與實際後端 | `npm --prefix connect-four/frontend run test:e2e` |

- 測試命令來自 research §4；實作與執行時再查證環境及指令。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端與資料存取

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`members`（research §3–4；遷移及 Store 接通後） | D1 | US1 | 席位與準備未提交，既有收據重做 | Bearer 解析與畫面 |
| `OnlineRoomStore.play`、`savedGame`（research §3–4；Store 與棋步可寫後） | D2 | US1、US2 | 重送棋步、裁定未提交 | HTTP 狀態或先手呈現 |
| `OnlineRoomStore.sync`、`leave`、`assessRooms`、`members`（research §3–4；在線資料和 Store 可寫後） | D1、D2、D3 | US2、US3 | 最後在線誤寫、逾時裁定未保存 | 定時接線、HTTP 身分驗證 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready`（合約 B1 接通後） | B1 | US1 | 房碼、有效席、準備與重送的外部效果 | 瀏覽器錯誤提示 |
| `POST /api/online/rooms/{roomId}/moves`（合約 B2 接通後） | B2 | US1、US2 | 授權、重力、回合與終局 | 顯示舊回應、背景評估歸因 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave`（合約 B3 接通後） | B3 | US1、US2 | 原席恢復、拒絕房外、離開效果 | 不能以 sync 當唯讀；併發背景寫入可能遮蔽提交者 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`（合約 B4 接通後） | B4、D4 | US3 | 排序、字幕原文、長度及權限，恢復時讀回保存內容 | 缺公開 D4 存取宣告，不能直接識別聊天交易內部寫入者 |

### 畫面

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| 「線上雙人」到等候、準備、既有模式（UI O1/O5 實作後） | F1 | US1 | 同房顯示、模式、房碼與操作 | 准入執行緒是否重疊 |
| 棋盤欄、回合、確認及結果（UI O2 與同步接通後） | F2 | US1 | 雙頁一致、延遲、破壞舊快照順序 | SQL 交易內部次序 |
| 離開確認、等待重連、原頁重整（UI O3 與 B3 接通後） | F3 | US2 | 重連、逾時與認輸呈現 | 由哪個寫入者最早完成裁定 |
| 聊天輸入、清單與房外限制（UI O4、B4 接通後） | F4 | US3 | 文字、草稿、順序及原頁重整 | 序號分配使用何種鎖 |

### 操作、提交與首次觀測

以 OpenAPI info.description、B2/B3/B4、plan B3、DBML D3、research §3–4 與原始 Store 讀取宣告為依據。落子拒絕保護棋步及手數，若期限已生效，仍應在回應前保存獨立裁定。可用資格與當前輪次依個案控制。

| 情境與角色 | 保留的 HTTP 證據 | 較小且可控制的公開命令 | 最小反例與首讀 |
| --- | --- | --- | --- |
| 落子、到期者遇在線對手 | BE-31 保留傳輸、實際授權與回應 | DB-09，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 傳回期限適用的結果但漏寫 timeout，被排程補寫。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 離開、到期者遇在線對手 | BE-36 保留傳輸、實際授權與回應 | DB-14，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 傳回期限適用的結果但漏寫 timeout，被排程補寫。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 同步、到期者遇在線對手 | BE-41 保留傳輸、實際授權與回應 | DB-19，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 傳回期限適用的結果但漏寫 timeout，被排程補寫。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 發訊息、到期者遇在線對手 | BE-63 保留傳輸、實際授權與回應 | B4 HTTP 為已知寫入邊界；GET 只讀，沒有可控制的 Store/Service 聊天寫入宣告 | 傳回期限適用的結果但漏寫 timeout，被排程補寫。savedGame 與 members 在命令回傳後、同步前；再以 B4 GET 觀察訊息。背景歸因留為風險。 |
| 落子、到期者遇可續局的暫離對手 | BE-32 保留傳輸、實際授權與回應 | DB-10，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 先替仍暫離的對手判勝，或替已到期者續期。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 離開、到期者遇可續局的暫離對手 | BE-37 保留傳輸、實際授權與回應 | DB-15，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 先替仍暫離的對手判勝，或替已到期者續期。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 同步、到期者遇可續局的暫離對手 | BE-42 保留傳輸、實際授權與回應 | DB-20，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 先替仍暫離的對手判勝，或替已到期者續期。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 發訊息、到期者遇可續局的暫離對手 | BE-64 保留傳輸、實際授權與回應 | B4 HTTP 為已知寫入邊界；GET 只讀，沒有可控制的 Store/Service 聊天寫入宣告 | 先替仍暫離的對手判勝，或替已到期者續期。savedGame 與 members 在命令回傳後、同步前；再以 B4 GET 觀察訊息。背景歸因留為風險。 |
| 落子、到期者遇同時到期對手 | BE-33 保留傳輸、實際授權與回應 | DB-11，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 缺少 void 提交，回傳後才被另一個操作補寫。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 離開、到期者遇同時到期對手 | BE-38 保留傳輸、實際授權與回應 | DB-16，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 缺少 void 提交，回傳後才被另一個操作補寫。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 同步、到期者遇同時到期對手 | BE-43 保留傳輸、實際授權與回應 | DB-21，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 缺少 void 提交，回傳後才被另一個操作補寫。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 發訊息、到期者遇同時到期對手 | BE-65 保留傳輸、實際授權與回應 | B4 HTTP 為已知寫入邊界；GET 只讀，沒有可控制的 Store/Service 聊天寫入宣告 | 缺少 void 提交，回傳後才被另一個操作補寫。savedGame 與 members 在命令回傳後、同步前；再以 B4 GET 觀察訊息。背景歸因留為風險。 |
| 落子、仍在線者遇到期對手 | BE-34 保留傳輸、實際授權與回應 | DB-12，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 有效在線的發起者做成原命令，遮蔽本應先確定的 timeout。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 離開、仍在線者遇到期對手 | BE-39 保留傳輸、實際授權與回應 | DB-17，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 有效在線的發起者做成原命令，遮蔽本應先確定的 timeout。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 同步、仍在線者遇到期對手 | BE-44 保留傳輸、實際授權與回應 | DB-22，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 有效在線的發起者做成原命令，遮蔽本應先確定的 timeout。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 發訊息、仍在線者遇到期對手 | BE-66 保留傳輸、實際授權與回應 | B4 HTTP 為已知寫入邊界；GET 只讀，沒有可控制的 Store/Service 聊天寫入宣告 | 有效在線的發起者做成原命令，遮蔽本應先確定的 timeout。savedGame 與 members 在命令回傳後、同步前；再以 B4 GET 觀察訊息。背景歸因留為風險。 |
| 落子、仍可續局的暫離者遇到期對手 | BE-35 保留傳輸、實際授權與回應 | DB-13，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 把有效但暫離的發起者當在線，或漏掉同步／離開的專屬合法效果。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 離開、仍可續局的暫離者遇到期對手 | BE-40 保留傳輸、實際授權與回應 | DB-18，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 誤把尚未在線的離開者判為 timeout 勝方，跳過其仍有資格的認輸。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 同步、仍可續局的暫離者遇到期對手 | BE-45 保留傳輸、實際授權與回應 | DB-23，同房、原身分雜湊、同一業務時刻並直連同一資料庫 | 已實際同步返回仍維持等待；小華是期限內可返回的一席。savedGame 與 members 在命令回傳後、同步前；原成員的同步或定時評估可能補寫，故 Store 期間均排除。 |
| 發訊息、仍可續局的暫離者遇到期對手 | BE-67 保留傳輸、實際授權與回應 | B4 HTTP 為已知寫入邊界；GET 只讀，沒有可控制的 Store/Service 聊天寫入宣告 | 把有效但暫離的發起者當在線，或漏掉同步／離開的專屬合法效果。savedGame 與 members 在命令回傳後、同步前；再以 B4 GET 觀察訊息。背景歸因留為風險。 |

- 同步回應常能把漏掉的裁定重算正確，因此錯誤回應後先查 Store。DB-05 驗證 5 秒門檻及同步確實有更新作用；BE-54 確認 GET 不能代替同步。DB-07 只由公開 assessRooms 呼叫，驗已保存的結果，不能用它證明線上排程已接好。排程實際跑過的可能性由 HTTP 風險保留。
- UI、HTTP、Service 與 Store 在同一業務操作有不同範圍。UI 會自動輪詢，無法隔離首個寫入。Service 的 play、leave、sync 有 authorization，但只看到宣告、建構未完整，沒有獨立交易接線證據；Domain 的 play、resign、evaluate、checkIn、finish 能改記憶體規則，無法在同一角色授權下提交。Store 的 tokenHash 能對照原席，獨立連線能取證已提交值；不拿 Store 結果替代真實 Bearer、HTTP 狀態或 FE-08 的瀏覽器驗收。
- 設定條件不能互換。BE-48 與 BE-49 對比對手先返回與自身也到期；DB-06 捕捉回應正確但期限未更新；DB-08 與 BE-53 捕捉合法命令成功卻改寫在線。BE-28 的 first read 在重送前，避免重送補上認輸寫入。BE-47 驗原收據無法復活逾期席。
- BE-17 至 BE-23 的棋步拒絕在任何同步前讀保存棋譜，能識別「拒絕但已落子」。BE-46 用相同致勝棋步識別先裁定超時的分支；BE-51、BE-52 每次提交均先取證，再允許後一步，能抓到同一勝方下錯裁原因的情形。並發的請求由 DB-04、BE-05、BE-61 驗外部一致性。
- BE-07 比對三次開局識別和保存值，後續快照不能掩蓋曾經開多局；BE-24 在新人准入前驗 ready 以及有效席位，避免准入時重設掩蓋離房遺漏。
- FE-03 在正常輪詢能救回畫面之前取證；FE-07 有另外量測遵守成功確認起點。BE-60 在重送前使用唯讀 GET，重送不能掩蓋第一次漏寫。BE-68 從新服務的同一房讀回排序與裁定。

- 房務只讀用 members、savedGame，命令選 HTTP 與可直接連庫的公開 Store。createRoom、addMember、createGame、addMove 可分別寫入資料，保留作為底層公開操作的候選，但略過准入、原身分、重送或同一業務交易的部分條件，不能替代其對應的正式案例。
- 對於排序、恢復與純文字，聊天的 GET、同步與顯示只在各自效果下取證。同步會刷新在線；只讀訊息在跨聊天室副作用的首讀之後進行。其他發送者與重送案例具有獨立識別，不能代替原命令提交。
- 定時分支有等待、單人勝及雙到期；對等待的持久 room.status 尚缺公開唯讀回傳，使用 HTTP 的行為結果與 Store 的 in_progress、在線時間確認可驗部分。不以沒有新棋步宣稱已證明首次 paused 提交。


## 測試資料與環境

### 環境

- **資料庫**：MySQL 8.4 Testcontainers，connect_four_test，以已套用遷移的獨立資料庫開始每個案例及參數子例。服務重啟案只停應用，沿用同一資料庫。
- **資料存取**：依 research §3–4，Store 使用已遷移資料庫的獨立 JDBC 連線。所有準備可在啟動應用並完成遷移後停止 HTTP 應用，再以 Store 建立與觀測；此時不運行線上排程。R、M1、M2 作為 Store 參數時使用測試提供、尾碼分別為 001、011、012 的 UUID，其餘 UUID 固定以案例建出的回傳為準。H1、H2 為 A、B 的個別憑證雜湊；O1 至 O6 對應下列固定操作 UUID 的尾碼，Q1 至 Q6 為各次標準化請求的對應摘要，同操作重送沿用原摘要。
- **HTTP**：後端整合啟用 online；使用測試服務回報的實際埠、獨立 HTTP 連線。A、B、X 為隔離的測試用高熵分頁憑證，分別對應小明、小華、小美，只放 Authorization。C、R、G、M1、M2 的字樣是要以實際回傳代入的值。新操作使用明列 operationId；未特別標記的棋譜逐手以新的 UUID，尾碼用 100 加手數，照每步的當前身分送出。
- **時間**：T = 2026-12-13T00:00:00Z。未指定時鐘推進的整合案例保持 T；微秒精度。5 秒與 30 秒均含門檻。斷線情境以時鐘與明示的同步時點安排，不用實際睡眠替代。兩人進入一手棋局時，雙方先用已驗證的公開同步或 Store sync 在 T 明確確認在線，再推進時鐘。
- **先手**：一般固定小明；指定小華先手的子例固定小華；以源資料可控制的抽籤結果驗證交接。指定黃席先手的反查案使用空局的替代先手設定。
- **雙頁**：Vite 5194 與隔離後端 8194，Playwright Chromium 開啟各自獨立 BrowserContext；每例使用乾淨資料庫與新頁面。FR-017 的起點為模式選單。
- **斷線**：指定頁面的網路隔離可保持原分頁身分；用公開同步請求及其結果確認最後在線基準，控制伺服器業務時鐘。斷線案以回應與畫面事件判定何時讀取。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 存取等候房 | R、M1、小明、紅席、K7M4PX，時間 T | 以 `OnlineRoomStore.registerRoom(R,"K7M4PX",M1,"小明",H1,O1,Q1,T)` 建房。 | US1 DB-01 之後 |
| 存取雙人房 | 小明與小華，初始準備皆 false | 「存取等候房」由 `OnlineRoomStore.joinRoom("K7M4PX",M2,"小華",H2,O2,Q2,T)` 加入。 | US1 DB-02 之後 |
| 存取空局 | 小明先手；G 取雙方準備後公開的棋局識別 | 「存取雙人房」依序 `OnlineRoomStore.ready(R,H1,O3,Q3,T,先手小明)`、`OnlineRoomStore.ready(R,H2,O4,Q4,T,先手小明)`。 | US1 DB-03 之後 |
| 存取一手 | 小明在第 1 欄底列有紅棋，小華下一手 | 「存取空局」由小明 `OnlineRoomStore.play(R,H1,O5,Q5,G,1,1,T)`。 | US1 DB-04 之後 |
| 單人等候房 | 小明獨坐紅席；C、R、M1 取建房 201 的 room.code、room.id、room.youMemberId | 小明持 A 送 `POST /api/online/rooms` `{"operationId":"10000000-0000-4000-8000-000000000011","nickname":"小明"}`。 | US1 BE-01 之後 |
| 雙人等候房 | 小明、小華均未準備；M2 取小華加入回應的 room.youMemberId | 「單人等候房」，小華持 B 呼叫 `POST /api/online/rooms/join` `{"operationId":"10000000-0000-4000-8000-000000000012","code":"C","nickname":"小華"}`。 | US1 BE-02 之後 |
| 小明已準備 | 只有小明準備，棋局尚未建立 | 「雙人等候房」，小明送 `POST /api/online/rooms/{roomId}/ready` `{"operationId":"10000000-0000-4000-8000-000000000013"}`。 | US1 BE-06 之後 |
| HTTP 空局 | 小明先手，手數 0，G 取準備確認的 game.id | 「小明已準備」，小華送 `POST /api/online/rooms/{roomId}/ready` `{"operationId":"10000000-0000-4000-8000-000000000014"}`。 | US1 BE-07 之後 |
| HTTP 一手 | 小明在第 1 欄底列有紅棋，小華下一手 | 「HTTP 空局」，小明送 `POST /api/online/rooms/{roomId}/moves` `{"operationId":"10000000-0000-4000-8000-000000000015","gameId":"G","turnNumber":1,"columnNumber":1}`。 | US1 BE-08 之後 |
| HTTP 直四終局 | 7 手，勝方小明 | 「HTTP 空局」按棋譜 1,2,1,2,1,2,1 落子。 | US1 BE-11 之後 |
| 兩頁一手 | 不同前景頁的小明、小華；小明在第 1 欄底列有紅棋 | 開兩個獨立頁面。小明在線上雙人以「小明」建房，小華以他的房碼和「小華」加入。各按「準備」，小明點第 1 欄，等雙頁都顯示手數 1。 | US1 FE-01 之後 |
| 存取計時局 | 「存取一手」，小明最後在線 T，小華最後在線 T+26 秒，小華輪到 | T+26 秒小華用 `OnlineRoomStore.sync(R,H2,T+26 秒的 Clock)`。當時小明未到期。 | US2 DB-05 之後 |
| HTTP 計時局 | 「HTTP 一手」，小明最後在線 T，小華最後在線 T+26 秒，小華輪到 | T+26 秒小華送 `POST /api/online/rooms/{roomId}/sync`，當時小明未到期。 | US2 BE-27 之後 |
| HTTP 一則訊息 | 「HTTP 一手」，序號 1 是小明的「你好」 | 小明送 `POST /api/online/rooms/{roomId}/messages` `{"operationId":"10000000-0000-4000-8000-000000000051","messageText":"你好"}`。 | US3 BE-53 之後 |

**驗算**：棋譜依重力逐手加至最低空列，偶數手屬後手。直四前 6 手兩欄各 3 顆；第 7 手落欄 1 第 4 列。兩斜線棋譜的第 15 手均落在第 4 列。兩個 42 手棋譜前 41 手均無連四，末手填至第 6 列，只有滿盤連四組出現勝線。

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

- 欄位和值以型別和值比對；清單「恰好」只容許列出的項目，寫明有序者按項比對。盤面從最頂列到最底列，座標由左、由底各從 1 開始。棋步用 (手數,欄) 與觀測到的識別對照；兩個房間快照依房間識別與 revision 比對。
- 「保持」以輸入前先讀得的同一欄位與輸入後首個指定通道比對；未列欄位不檢查。「回應不含」同時檢查無可讀欄位與原值；「沒有」或「看到」對應指定呈現面。
- HTTP 代碼與 code 的值以合約比較；文字逐字比對（勝方及敗方替換實際姓名），沒有固定文案則核對對應原因。座位與會員以實際 ID 綁定。
- 「≤ 2,000 ms」使用同一單調時鐘的實測差。回應接收與兩項狀態呈現各自記時。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：開兩個獨立頁面，建房、準備並交替落子到七手直連四。 由 FE-01 驗證。

#### DB-01 建房後讀回房主席位


- **類型**：TDD Slice

- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`OnlineRoomStore.members(R)`

- **意圖**：防止建房確認後房主席位沒有保存

- **前置條件**：環境段「資料庫」與「資料存取」

- **輸入**：`OnlineRoomStore.registerRoom(R,"K7M4PX",M1,"小明",H1,O1,Q1,T)`

- **觀測通道**：公開 Admission 及另一連線讀取 `OnlineRoomStore.members(R)`

- **預期輸出**：Admission 房間與成員識別為 R、M1；有效席恰好 M1、小明、紅席，ready 為 false。

- **必須不變**：無。此操作前沒有該房的可讀狀態。

- **預期 Red**：Admission 含 M1，成員清單卻空。

- **需求依據**：FR-001、FR-015



#### DB-02 補入空席後讀回兩個席位


- **類型**：TDD Slice

- **介面／seam**：D1／`OnlineRoomStore.joinRoom`、`OnlineRoomStore.members(R)`

- **意圖**：防止准入確認只出現在回應

- **前置條件**：Fixture「存取等候房」

- **輸入**：`OnlineRoomStore.joinRoom("K7M4PX",M2,"小華",H2,O2,Q2,T)`

- **觀測通道**：公開 Admission 與提交後 `OnlineRoomStore.members(R)`

- **預期輸出**：Admission 為房 R、會員 M2；席位恰好 M1 紅席、M2 黃席，兩人均未準備。

- **必須不變**：小明仍是 R 的紅席。

- **預期 Red**：回來的是 M2，但只有小明有席。

- **需求依據**：FR-001、FR-002、FR-015



#### DB-03 兩人準備只保存一個空局


- **類型**：TDD Slice

- **介面／seam**：D1、D2／`OnlineRoomStore.ready`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止準備重送產生第二個棋局

- **前置條件**：Fixture「存取雙人房」

- **輸入**：小明先送 `ready(R,H1,O3,Q3,T,先手小明)`，小華送 `ready(R,H2,O4,Q4,T,先手小明)`，再重送 O4 原輸入。

- **觀測通道**：三個公開回傳；每步後用 `OnlineRoomStore.savedGame(R)`；另外以 `OnlineRoomStore.members(R)` 確認雙方原席。

- **預期輸出**：首步無棋局；第二步和重送均讀到同一 G、首手 M1、零棋步、結果 in_progress。

- **必須不變**：兩個成員識別與席位保持。

- **預期 Red**：最後一次讀出不同 G。

- **需求依據**：FR-003、FR-015、FR-016



#### DB-04 同一手同時提交只寫入一棋


- **類型**：TDD Slice

- **介面／seam**：D1、D2／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同一操作識別在重疊落子中生效兩次

- **前置條件**：Fixture「存取空局」

- **輸入**：以兩個連線並發提交兩次 `OnlineRoomStore.play(R,H1,O5,Q5,G,1,1,T)`，兩次均完成後讀取。

- **觀測通道**：兩個 Played 收據及另一連線 `OnlineRoomStore.savedGame(R)`。兩次資料庫命令都應獨立取得公共連線。

- **預期輸出**：兩個收據的原始棋步均為第 1 手、第 1 欄、第 1 列、紅棋；保存棋步清單恰好 [(1,1)]，回傳現況手數 1、由 M2 下一手。

- **必須不變**：G、先手 M1、結果 in_progress 保持。

- **預期 Red**：同一收據看似成功，但保存有第 2 棋或多換一次手。

- **需求依據**：FR-005、FR-015、FR-016、SC-003



#### BE-01 建房回傳可分享房碼


- **類型**：TDD Slice

- **介面／seam**：B1／`POST /api/online/rooms`

- **意圖**：防止建房確認沒有可分享的房碼

- **前置條件**：環境段「資料庫」與「HTTP」

- **輸入**：小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000011","nickname":"小明"}`，以相同 A 與 body 重送。

- **觀測通道**：兩次 HTTP 201 的 room、receipt。

- **預期輸出**：room.code 符合 1 至 32 字；初次 status 為 waiting、只有小明及其座位；重送回原房、原席、相等收據；回應不含 A。

- **必須不變**：無。此操作前沒有該房的可讀狀態。

- **預期 Red**：重送回第二個房間，或初次沒有房碼。

- **需求依據**：FR-001、FR-016



#### BE-02 朋友以房碼加入原房


- **類型**：TDD Slice

- **介面／seam**：B1／`POST /api/online/rooms/join`

- **意圖**：防止以朋友房碼加入卻分到另一房

- **前置條件**：Fixture「單人等候房」

- **輸入**：小華持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000012","code":"C","nickname":"小華"}`，嘗試以原操作重送。

- **觀測通道**：兩次 HTTP 201 及 `OnlineRoomStore.members(R)`

- **預期輸出**：兩次均為 R、C、小華的 M2 與原收據；有效席只有小明紅席、小華黃席。

- **必須不變**：房主 M1 和紅席維持。

- **預期 Red**：加入動作產生另一房或另一個會員識別。

- **需求依據**：FR-001、FR-002、FR-016、US1-1



#### BE-03 房滿拒絕第三人


- **類型**：TDD Slice

- **介面／seam**：B1／`POST /api/online/rooms/join`

- **意圖**：防止 ROOM_FULL 情境錯誤分配席位

- **前置條件**：Fixture「雙人等候房」

- **輸入**：房外小美持 X 送 `{"operationId":"10000000-0000-4000-8000-000000000016","code":"C","nickname":"小美"}`

- **觀測通道**：HTTP 回應與 `OnlineRoomStore.members(R)`

- **預期輸出**：409，code 等於 ROOM_FULL，有可理解的繁中原因且沒有房內快照。

- **必須不變**：R 的原有效席位維持。

- **預期 Red**：回 201 且新增第三席。

- **需求依據**：FR-002、US1-2



#### BE-04 不存在房碼拒絕加入


- **類型**：TDD Slice

- **介面／seam**：B1／`POST /api/online/rooms/join`

- **意圖**：防止 ROOM_NOT_FOUND 情境錯誤分配席位

- **前置條件**：Fixture「單人等候房」；NONE77 是全新資料庫中未建的房碼，若 C 恰為 NONE77，改用 NONE78。

- **輸入**：房外小美持 X 送 `{"operationId":"10000000-0000-4000-8000-000000000017","code":"NONE77","nickname":"小美"}`；若 C 等於 NONE77，則送 `{"operationId":"10000000-0000-4000-8000-000000000017","code":"NONE78","nickname":"小美"}`。

- **觀測通道**：HTTP 回應與 `OnlineRoomStore.members(R)`

- **預期輸出**：404，code 等於 ROOM_NOT_FOUND，有可理解的繁中原因且沒有房內快照。

- **必須不變**：R 的原有效席位維持。

- **預期 Red**：回 201 且小美獲分配席位。

- **需求依據**：FR-002、US1-2



#### BE-05 競爭最後一席只有一人成功


- **類型**：TDD Slice

- **介面／seam**：B1、D1／`POST /api/online/rooms/join`、`OnlineRoomStore.members(R)`

- **意圖**：防止兩份並發准入同時取得最後一席

- **前置條件**：Fixture「單人等候房」

- **輸入**：小華持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000018","code":"C","nickname":"小華"}`，小美持 X 送 `{"operationId":"10000000-0000-4000-8000-000000000019","code":"C","nickname":"小美"}`，並發送出，各自等回應。

- **觀測通道**：兩個 HTTP 回應，兩者完成後 `OnlineRoomStore.members(R)`

- **預期輸出**：狀態碼恰好 201、409，409 code 為 ROOM_FULL；兩個有效席恰好是小明與 201 的加入者。

- **必須不變**：小明的成員識別與紅席保持。

- **預期 Red**：兩次都回 201 且各自取得有效會員。

- **需求依據**：FR-002、FR-016、US1-2



#### BE-06 單方準備只更新本人


- **類型**：TDD Slice

- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`

- **意圖**：防止單方準備提前開局

- **前置條件**：Fixture「雙人等候房」

- **輸入**：小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000013"}`

- **觀測通道**：HTTP 回應、`OnlineRoomStore.savedGame(R)`

- **預期輸出**：200；小明 ready 為 true、小華為 false，status 為 waiting、game 為 null；保存查無棋局。

- **必須不變**：兩個原席保持。

- **預期 Red**：僅小明準備已讀到 playing 與 G。

- **需求依據**：FR-003、US1-3



#### BE-07 第二席準備後開出同一個空局


- **類型**：TDD Slice

- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`

- **意圖**：防止雙人準備建立的開局不一致

- **前置條件**：Fixture「小明已準備」；獨立兩輪，先手來源分別指定小明、小華。

- **輸入**：小華持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000014"}`；小華重送原請求；小明以新操作 `{"operationId":"10000000-0000-4000-8000-000000000020"}` 再送準備。

- **觀測通道**：HTTP 200 的 room、receipt；各次後 `OnlineRoomStore.savedGame(R)`；讀完立即持小華原識別以輸入不同操作 UUID 再發一個準備，驗證同 G。

- **預期輸出**：每輪恰有一 G、空 6×7 盤、moveCount=0、turnNumber=1；firstMemberId、currentMemberId 均等於該輪指定者。原請求重送的收據同初次，後續準備的棋局仍為 G。

- **必須不變**：兩席與所屬成員保持。

- **預期 Red**：重送出現第二個 G。

- **需求依據**：FR-003、FR-016、US1-3



#### BE-08 合法落子符合重力並換手


- **類型**：TDD Slice

- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`

- **意圖**：防止合法落子確認後盤面未反映有效棋步

- **前置條件**：Fixture「HTTP 空局」

- **輸入**：小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000015","gameId":"G","turnNumber":1,"columnNumber":1}`，再由小華持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000021","gameId":"G","turnNumber":2,"columnNumber":1}`。

- **觀測通道**：兩個 HTTP 回應及各次已提交棋步 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：皆 200；第 1 手落 (欄1,列1,紅)，第 2 手落 (欄1,列2,黃)，moveCount 依序 1、2，下一手依序 M2、M1；保存順序同回應。

- **必須不變**：G、先手、結果 in_progress 不變。

- **預期 Red**：黃棋覆蓋底列紅棋。

- **需求依據**：FR-004、FR-005



#### BE-09 雙方同步同一已確認棋局


- **類型**：TDD Slice

- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`

- **意圖**：防止另一成員同步取得不同棋盤

- **前置條件**：Fixture「HTTP 一手」

- **輸入**：T 由 A、B 分別同步；X 隨後以同 R 同步。

- **觀測通道**：兩個原成員快照與訪客 HTTP 錯誤。

- **預期輸出**：兩次 200 同 R、G、盤面，moveCount=1、currentMemberId=M2；youMemberId 分別 M1、M2。X 得 403 ROOM_FORBIDDEN，無盤面或訊息。

- **必須不變**：既有棋局識別、盤面、手數、下一手及結果維持前置值。

- **預期 Red**：小華仍看到 0 手，或 X 回應帶上棋盤。

- **需求依據**：FR-004、FR-016、US1-4



#### BE-10 兩份同手 HTTP 只確認一次


- **類型**：TDD Slice

- **介面／seam**：B2、D1、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止 HTTP 重送使同一手在房內生效兩次

- **前置條件**：Fixture「HTTP 空局」；使用同一原憑證與兩條連線，業務時鐘固定在 T。

- **輸入**：小明持 A 並發送兩次 `{"operationId":"10000000-0000-4000-8000-000000000015","gameId":"G","turnNumber":1,"columnNumber":1}`。

- **觀測通道**：兩次 HTTP 回應；收到兩次回應即用 `OnlineRoomStore.savedGame(R)`，之後才由雙方各同步。

- **預期輸出**：兩次 200，兩份原收據相同；保存棋步恰好 [(1,1)]，兩份同步均顯示手數 1，只有同一紅棋，且由小華接第 2 手。

- **必須不變**：G、先手、原席位與結果 in_progress 不變。

- **預期 Red**：相同 body 確認兩顆棋，或只有一顆但換手兩次。

- **需求依據**：FR-005、FR-016、SC-003



#### BE-11 直連四的終局裁定


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止直連四判成其他結果

- **前置條件**：Fixture「HTTP 空局」；按棋譜先完成 1,2,1,2,1,2，確認尚未終局。

- **輸入**：小明送 `{"operationId":"10000000-0000-4000-8000-000000000022","gameId":"G","turnNumber":7,"columnNumber":1}`。

- **觀測通道**：命令 HTTP 回應、`OnlineRoomStore.savedGame(R)`，再由雙方同步。

- **預期輸出**：200；最後一棋在欄 1、列 4；moveCount=7、status=finished、result=connect_four、winnerMemberId=M1、currentMemberId 與 turnNumber 皆 null。保存棋譜與雙方結果相同。

- **必須不變**：先前棋步順序及 G 不變。

- **預期 Red**：最後一手後仍為 in_progress 或結果與勝方不同。

- **需求依據**：FR-005、FR-006、FR-015、US1-6



#### BE-12 橫連四的終局裁定


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止橫連四判成其他結果

- **前置條件**：Fixture「HTTP 空局」；按棋譜先完成 1,1,2,2,3,3，確認尚未終局。

- **輸入**：小明送 `{"operationId":"10000000-0000-4000-8000-000000000022","gameId":"G","turnNumber":7,"columnNumber":4}`。

- **觀測通道**：命令 HTTP 回應、`OnlineRoomStore.savedGame(R)`，再由雙方同步。

- **預期輸出**：200；最後一棋在欄 4、列 1；moveCount=7、status=finished、result=connect_four、winnerMemberId=M1、currentMemberId 與 turnNumber 皆 null。保存棋譜與雙方結果相同。

- **必須不變**：先前棋步順序及 G 不變。

- **預期 Red**：最後一手後仍為 in_progress 或結果與勝方不同。

- **需求依據**：FR-005、FR-006、FR-015、US1-6



#### BE-13 右上斜連四的終局裁定


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止右上斜連四判成其他結果

- **前置條件**：Fixture「HTTP 空局」；按棋譜先完成 4,5,3,6,5,1,4,6,6,3,4,1,5,3，確認尚未終局。

- **輸入**：小明送 `{"operationId":"10000000-0000-4000-8000-000000000022","gameId":"G","turnNumber":15,"columnNumber":6}`。

- **觀測通道**：命令 HTTP 回應、`OnlineRoomStore.savedGame(R)`，再由雙方同步。

- **預期輸出**：200；最後一棋在欄 6、列 4；moveCount=15、status=finished、result=connect_four、winnerMemberId=M1、currentMemberId 與 turnNumber 皆 null。保存棋譜與雙方結果相同。

- **必須不變**：先前棋步順序及 G 不變。

- **預期 Red**：最後一手後仍為 in_progress 或結果與勝方不同。

- **需求依據**：FR-005、FR-006、FR-015、US1-6



#### BE-14 右下斜連四的終局裁定


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止右下斜連四判成其他結果

- **前置條件**：Fixture「HTTP 空局」；按棋譜先完成 3,2,2,3,5,1,1,4,4,5,2,1,3,7，確認尚未終局。

- **輸入**：小明送 `{"operationId":"10000000-0000-4000-8000-000000000022","gameId":"G","turnNumber":15,"columnNumber":2}`。

- **觀測通道**：命令 HTTP 回應、`OnlineRoomStore.savedGame(R)`，再由雙方同步。

- **預期輸出**：200；最後一棋在欄 2、列 4；moveCount=15、status=finished、result=connect_four、winnerMemberId=M1、currentMemberId 與 turnNumber 皆 null。保存棋譜與雙方結果相同。

- **必須不變**：先前棋步順序及 G 不變。

- **預期 Red**：最後一手後仍為 in_progress 或結果與勝方不同。

- **需求依據**：FR-005、FR-006、FR-015、US1-6



#### BE-15 滿盤無連四的終局裁定


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止滿盤無連四判成其他結果

- **前置條件**：Fixture「HTTP 空局」；按棋譜先完成 2,5,6,1,4,7,5,2,4,2,5,5,3,4,2,4,4,2,2,1,6,6,4,6,6,7,5,6,5,7,7,7,7,3,3,1,3,3,1,1,1，確認尚未終局。

- **輸入**：小華送 `{"operationId":"10000000-0000-4000-8000-000000000022","gameId":"G","turnNumber":42,"columnNumber":3}`。

- **觀測通道**：命令 HTTP 回應、`OnlineRoomStore.savedGame(R)`，再由雙方同步。

- **預期輸出**：200；最後一棋在欄 3、列 6；moveCount=42、status=finished、result=draw、winnerMemberId=null、currentMemberId 與 turnNumber 皆 null。保存棋譜與雙方結果相同。

- **必須不變**：先前棋步順序及 G 不變。

- **預期 Red**：最後一手後仍為 in_progress 或結果與勝方不同。

- **需求依據**：FR-005、FR-006、FR-015、US1-6



#### BE-16 滿盤最後一手連四的終局裁定


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止滿盤最後一手連四判成其他結果

- **前置條件**：Fixture「HTTP 空局」；按棋譜先完成 1,5,6,3,7,3,6,7,6,3,5,5,5,2,3,7,1,7,4,2,7,5,2,5,7,3,3,1,1,2,4,4,2,6,4,2,6,1,1,4,6，確認尚未終局。

- **輸入**：小華送 `{"operationId":"10000000-0000-4000-8000-000000000022","gameId":"G","turnNumber":42,"columnNumber":4}`。

- **觀測通道**：命令 HTTP 回應、`OnlineRoomStore.savedGame(R)`，再由雙方同步。

- **預期輸出**：200；最後一棋在欄 4、列 6；moveCount=42、status=finished、result=connect_four、winnerMemberId=M2、currentMemberId 與 turnNumber 皆 null。保存棋譜與雙方結果相同。

- **必須不變**：先前棋步順序及 G 不變。

- **預期 Red**：最後一手後仍為 in_progress 或結果與勝方不同。

- **需求依據**：FR-005、FR-006、FR-015、US1-6



#### BE-17 錯誤玩家被拒


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止錯誤玩家造成未授權的棋局變更

- **前置條件**：Fixture「HTTP 一手」；使用小明 A，當前玩家是小華。

- **輸入**：`{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"G","turnNumber":2,"columnNumber":2}`

- **觀測通道**：HTTP 拒絕回應與回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：409，code 等於 WRONG_TURN，回應不包含已確認的新棋步。

- **必須不變**：保存的棋局識別、棋步、手數、裁定及勝方皆維持輸入前的值。

- **預期 Red**：收到拒絕但已保存額外棋步。

- **需求依據**：FR-005、US1-5



#### BE-18 錯誤手數被拒


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止錯誤手數造成未授權的棋局變更

- **前置條件**：Fixture「HTTP 一手」；使用小華 B。

- **輸入**：`{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"G","turnNumber":1,"columnNumber":2}`

- **觀測通道**：HTTP 拒絕回應與回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：409，code 等於 STALE_TURN，回應不包含已確認的新棋步。

- **必須不變**：保存的棋局識別、棋步、手數、裁定及勝方皆維持輸入前的值。

- **預期 Red**：收到拒絕但已保存額外棋步。

- **需求依據**：FR-005、US1-5



#### BE-19 錯誤棋局被拒


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止錯誤棋局造成未授權的棋局變更

- **前置條件**：Fixture「HTTP 一手」；小華持 B，送明列未建立的棋局識別。

- **輸入**：`{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"20000000-0000-4000-8000-000000000099","turnNumber":2,"columnNumber":2}`

- **觀測通道**：HTTP 拒絕回應與回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：409，code 等於 STALE_TURN，回應不包含已確認的新棋步。

- **必須不變**：保存的棋局識別、棋步、手數、裁定及勝方皆維持輸入前的值。

- **預期 Red**：收到拒絕但已保存額外棋步。

- **需求依據**：FR-005、US1-5



#### BE-20 滿欄被拒


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止滿欄造成未授權的棋局變更

- **前置條件**：Fixture「HTTP 空局」；先在第 3 欄輪流下六手，再用小明 A。

- **輸入**：`{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"G","turnNumber":7,"columnNumber":3}`

- **觀測通道**：HTTP 拒絕回應與回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：409，code 等於 COLUMN_FULL，回應不包含已確認的新棋步。

- **必須不變**：保存的棋局識別、棋步、手數、裁定及勝方皆維持輸入前的值。

- **預期 Red**：收到拒絕但已保存額外棋步。

- **需求依據**：FR-005、US1-5



#### BE-21 欄號超出 1–7 被拒


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同一 1–7 欄位界線的越界輸入造成行棋變更

- **前置條件**：Fixture「HTTP 一手」；使用小華 B。

- **輸入**：獨立重建後各送 `{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"G","turnNumber":2,"columnNumber":0}` 與 `{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"G","turnNumber":2,"columnNumber":8}`。

- **觀測通道**：HTTP 拒絕回應與回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：400，code 等於 INVALID_COLUMN，回應不包含已確認的新棋步。

- **必須不變**：保存的棋局識別、棋步、手數、裁定及勝方皆維持輸入前的值。

- **預期 Red**：收到拒絕但已保存額外棋步。

- **需求依據**：FR-005、US1-5



#### BE-22 終局後落子被拒


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止終局後落子造成未授權的棋局變更

- **前置條件**：Fixture「HTTP 直四終局」；使用小華 B。

- **輸入**：`{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"G","turnNumber":8,"columnNumber":2}`

- **觀測通道**：HTTP 拒絕回應與回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：409，code 等於 GAME_FINISHED，回應不包含已確認的新棋步。

- **必須不變**：保存的棋局識別、棋步、手數、裁定及勝方皆維持輸入前的值。

- **預期 Red**：收到拒絕但已保存額外棋步。

- **需求依據**：FR-005、US1-5



#### BE-23 訪客落子被拒


- **類型**：TDD Slice

- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止訪客落子造成未授權的棋局變更

- **前置條件**：Fixture「HTTP 一手」；使用小美 X，僅知道 R、G。

- **輸入**：`{"operationId":"10000000-0000-4000-8000-000000000023","gameId":"G","turnNumber":2,"columnNumber":2}`

- **觀測通道**：HTTP 拒絕回應與回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：403，code 等於 ROOM_FORBIDDEN，回應不包含已確認的新棋步。

- **必須不變**：保存的棋局識別、棋步、手數、裁定及勝方皆維持輸入前的值。

- **預期 Red**：收到拒絕但已保存額外棋步。

- **需求依據**：FR-005、US1-5、FR-016



#### BE-24 等候時離開可由新人補位


- **類型**：TDD Slice

- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.members(R)`

- **意圖**：防止原準備狀態流入新人入房

- **前置條件**：Fixture「小明已準備」；小華保持未準備。

- **輸入**：小華持 B 離開 `{"operationId":"10000000-0000-4000-8000-000000000024"}`；讀取首次席位後，小美持 X 送 `POST /api/online/rooms/join` `{"operationId":"10000000-0000-4000-8000-000000000025","code":"C","nickname":"小美"}`。

- **觀測通道**：離開回應，加入前 `OnlineRoomStore.members(R)`，小美加入回應與 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：200、room=null；補位前只剩小明且 ready=false；小美 201，成員與席位為小明紅、小美黃，雙方未準備，沒有棋局。

- **必須不變**：R、C 和小明的會員識別、紅席維持。

- **預期 Red**：小明仍 ready=true，補位後讀到原準備。

- **需求依據**：FR-007、FR-016、US1-7



#### BE-25 最後一人離開後舊房碼失效


- **類型**：TDD Slice

- **介面／seam**：B3、B1、D1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`

- **意圖**：防止空房仍能以舊房碼加入

- **前置條件**：Fixture「單人等候房」

- **輸入**：小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000026"}`；小美持 X 以 `{"operationId":"10000000-0000-4000-8000-000000000027","code":"C","nickname":"小美"}` 加入。

- **觀測通道**：離開 HTTP 回應、`OnlineRoomStore.members(R)`、准入 HTTP 回應。

- **預期輸出**：離開 200、room=null；有效席清單恰好為空；加入 404 ROOM_NOT_FOUND。

- **必須不變**：無。原房主的有效席位在本步釋出，既有棋局不存在。

- **預期 Red**：空房接受小美，回 201。

- **需求依據**：FR-002、FR-007、US1-2、US1-7



#### BE-26 同一識別換內容不得再行棋


- **類型**：TDD Slice

- **介面／seam**：B2、D1／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止重用操作識別讓另一份請求取代已確認棋步

- **前置條件**：Fixture「HTTP 一手」

- **輸入**：小明持 A 用原操作識別送 `{"operationId":"10000000-0000-4000-8000-000000000015","gameId":"G","turnNumber":1,"columnNumber":2}`。

- **觀測通道**：HTTP 回應及 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：409 OPERATION_CONFLICT。

- **必須不變**：唯一棋步仍是 (1,1)，沒有新棋步。

- **預期 Red**：回 200 且先前欄 1 被欄 2 覆寫。

- **需求依據**：FR-016



#### FE-01 兩個獨立頁面建房到七手直連四


- **類型**：Acceptance Journey

- **介面／seam**：F1、F2、B1、B2、B3／建房、加入、準備、棋盤與終局

- **意圖**：防止兩位玩家無法從邀請完成同一局四子棋

- **前置條件**：環境段「雙頁」；兩個空白獨立頁面，先手小明。

- **輸入**：
  1. 小明選「線上雙人」，暱稱填小明，按「建立房間」。
  2. 小華選「線上雙人」，暱稱填小華，使用小明畫面的房碼按「加入房間」。
  3. 小明、小華依序按「準備」。
  4. 依小明欄 1、小華欄 2 交替，完成前六手。每步等兩頁確認才走下一步。
  5. 小明再點第 1 欄。

- **觀測通道**：兩個前景頁的房碼、席位、棋盤、手數、回合提示與欄按鈕狀態。

- **預期輸出**：
  1. 小明可見房碼、紅席與「等待朋友加入」。
  2. 兩頁顯示同一房碼、相同兩個席位及各自身分。
  3. 兩頁進入同一個空盤、手數 0，小明見「輪到你了」，小華欄按鈕不可用。
  4. 手數每次加 1；同一棋盤上欄 1 依序疊紅、欄 2 疊黃；每步只有下一手者可操作。
  5. 兩頁手數 7、紅棋連成第 1 欄底部四格，顯示「小明獲勝」，所有欄按鈕停用。

- **必須不變**：入房後房碼與兩席持續相同；新棋子不覆蓋舊棋。

- **預期 Red**：第七手後小華仍顯示 6 手且可落子。

- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6



#### FE-02 頁面說明房碼失效或房滿


- **類型**：TDD Slice

- **介面／seam**：F1、B1／線上雙人加入表單

- **意圖**：防止無法加入時頁面沒有可理解的對應原因

- **前置條件**：環境段「雙頁」；兩組獨立房。第一組由小明建房後即離開；第二組由小明建房、小華加入後保持等候。

- **輸入**：小美於各組用全新頁面選「線上雙人」，填小美及各自房碼，按「加入房間」。

- **觀測通道**：小美原頁提示、房間或等候視圖與 HTTP 回應。

- **預期輸出**：第一組顯示「找不到房間，或房碼已失效」；第二組顯示「房間已滿」。小美均留在表單且未取得座位。

- **必須不變**：第二組的兩位原成員與席位保持。

- **預期 Red**：失效和房滿都讓小美直接進入等候畫面或沒有對應提示。

- **需求依據**：FR-002、US1-2



#### FE-03 舊房況晚到時畫面不倒退


- **類型**：TDD Slice

- **介面／seam**：F2、B3／棋盤公開網路邊界與欄按鈕

- **意圖**：防止較低 revision 快照覆蓋新盤

- **前置條件**：Fixture「兩頁一手」；在雙頁原旅程安排的小明第 1 手前保留小華頁的一個空盤同步回應，並等另一回應已交付後再落第 1 手。

- **輸入**：於第 1 手前形成低 revision 回應但延後交付；確認高 revision 的第 1 手快照先送達小華頁並顯示手數 1，再送達低 revision 快照；到首個畫面觀測前不交付其他同房快照。

- **觀測通道**：記錄兩個回應的房間 R、revision 與交付順序，並在較舊回應被處理後、可能修復畫面的下一次回應前查看棋盤及控制。

- **預期輸出**：較低 revision 到達後仍一手，底列第 1 欄為紅，小華仍看到「輪到你了」。

- **必須不變**：高 revision 所呈現的房、棋盤、回合與欄按鈕狀態維持。

- **預期 Red**：已有確證的高→低交付後，畫面在下一輪前呈現 0 手。

- **需求依據**：FR-004、US1-4



#### FE-04 同機雙人仍可在原模式輪替


- **類型**：TDD Slice

- **介面／seam**：F1／模式選單與同機雙人棋盤

- **意圖**：防止線上入口破壞同機雙人

- **前置條件**：環境段「雙頁」

- **輸入**：選「同機雙人」，紅方點欄 1，黃方點欄 1。

- **觀測通道**：棋盤與回合、模式選單。

- **預期輸出**：兩次落子依序疊在欄 1 第 1、2 列，顏色紅、黃，回到紅方。

- **必須不變**：無。進入模式前沒有同機棋盤。

- **預期 Red**：兩次皆做紅棋。

- **需求依據**：FR-017、US1-8



#### FE-05 人機對戰仍可走完一人一機回合


- **類型**：TDD Slice

- **介面／seam**：F1／模式選單與人機棋盤

- **意圖**：防止線上入口讓人機模式沒有電腦接手

- **前置條件**：環境段「雙頁」

- **輸入**：選「人機對戰」；玩家在第 1 欄落子，等待電腦確認一手。

- **觀測通道**：棋盤、回合指示及電腦回合的欄按鈕。

- **預期輸出**：玩家先有一顆棋；電腦走棋期間不能再下；電腦落一個合法棋子後回交玩家。

- **必須不變**：電腦落子後玩家首棋仍在原格。

- **預期 Red**：玩家可連下第二顆，未看到電腦下棋。

- **需求依據**：FR-017、US1-8



#### FE-06 線上外觀符合房間及棋盤樣式


- **類型**：TDD Slice

- **介面／seam**：F1、F2／房間及棋盤的公開渲染

- **意圖**：防止線上棋盤失去指定的可辨識外觀

- **前置條件**：Fixture「兩頁一手」

- **輸入**：小華點第 2 欄；讀兩個不同顏色的棋子與欄按鈕。

- **觀測通道**：頁面實際計算樣式、按鈕鍵盤焦點、座位與棋子名稱。

- **預期輸出**：深藍背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C；字體宣告為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif；可用欄可聚焦且有欄名，棋子與座位可辨文字。

- **必須不變**：第一顆紅棋保持原格與紅色。

- **預期 Red**：兩種棋子都渲染成相同顏色。

- **需求依據**：FR-018、US1-8



#### FE-07 對手在 2 秒內看到已確認落子與新回合


- **類型**：TDD Slice

- **介面／seam**：F2、B3／兩個前景頁與同步 HTTP

- **意圖**：防止單次合法落子確認後對手顯示逾時

- **前置條件**：Fixture「兩頁一手」；本機隔離雙頁，沒有額外網路延遲。

- **輸入**：小華點第 2 欄，以 HTTP 成功確認該手的時間為起點，使用同一單調時鐘記錄小明頁面首次同時顯示該棋與新回合的時間。

- **觀測通道**：成功落子回應及小明頁面棋盤與回合。

- **預期輸出**：小明兩項狀態同時成立的時間減成功確認時間 ≤ 2,000 ms；顯示手數 2、底列欄 2 黃棋及「輪到你了」。

- **必須不變**：原紅棋維持底列欄 1。

- **預期 Red**：2,001 ms 時才同時出現黃棋和新回合。

- **需求依據**：NFR-001、SC-002、FR-004



### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：先下一手，隔離一方、控制最後在線時間，依情境返回或逾時。 由 FE-08 驗證。

#### DB-05 首次離線門檻由公開同步依原時鐘判定


- **類型**：TDD Slice

- **介面／seam**：D3、D2／`OnlineRoomStore.sync`、`OnlineRoomStore.members(R)`

- **意圖**：防止少於 5 秒即暫停

- **前置條件**：Fixture「存取一手」；每組重建且兩人在 T 最後在線。

- **輸入**：獨立子例由小華持 H2 在 T+4.999 秒、T+5 秒、T+5.001 秒各呼叫 `OnlineRoomStore.sync(R,H2,該時點的 Clock)`。

- **觀測通道**：Membership 與命令後 `OnlineRoomStore.members(R)`、`OnlineRoomStore.savedGame(R)`

- **預期輸出**：三組依序為 playing、paused、paused。僅小華 lastSeenAt 更新為呼叫時間，小明仍為 T。

- **必須不變**：既有棋局識別、棋步及手數維持前置值。 原結果 in_progress、勝方空。

- **預期 Red**：4.999 秒時已 paused，或 5 秒時仍 playing。

- **需求依據**：FR-009、FR-010、US2-2



#### DB-06 未滿 30 秒原成員續期並回到原局


- **類型**：TDD Slice

- **介面／seam**：D3、D2／`OnlineRoomStore.sync`、`OnlineRoomStore.members(R)`

- **意圖**：防止期限內原成員返回仍停在等待

- **前置條件**：Fixture「存取計時局」

- **輸入**：T+29.999 秒小明以 `OnlineRoomStore.sync(R,H1,T+29.999 秒的 Clock)` 返回。

- **觀測通道**：Membership 與 `OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：房間 playing；再取得原成員 M1；小明 lastSeenAt 為 T+29.999 秒；小華仍為 T+26 秒。

- **必須不變**：既有棋局識別、棋步及手數維持前置值。 原結果 in_progress、勝方空。

- **預期 Red**：回應 playing 但原成員最後在線仍為 T。

- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3



#### DB-07 定時評估本身提交適當狀態


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止只有同步才實際保存已到期的唯一裁定

- **前置條件**：Fixture「存取一手」 各組獨立；在線對手組採「存取計時局」，等待組於 T+20 秒僅小華同步，雙到期組兩人最後在線皆 T。 環境段「資料存取」中 HTTP 不運行，評估前先以唯讀確認結果仍 in_progress。

- **輸入**：各組於 T+30 秒只呼叫一次 `OnlineRoomStore.assessRooms(T+30 秒的 Clock)`；終局組在首次取證後再於 T+31 秒呼叫一次。

- **觀測通道**：每次評估完成即讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`

- **預期輸出**：在線組保存 timeout、勝方 M2；等待組保存 in_progress、勝方空；雙到期組保存 void、勝方空；再評估不更改任一終局。 兩個終局以同一資料庫的全新 Store 連線讀取。

- **必須不變**：棋步、兩人最後在線時間和成員識別保持。

- **預期 Red**：在線組唯讀仍見 in_progress，待後續同步才有勝方。

- **需求依據**：FR-010、FR-015、FR-016、US2-4



#### DB-08 正常落子本身不更新最後在線


- **類型**：TDD Slice

- **介面／seam**：D3、D2／`OnlineRoomStore.play`、`OnlineRoomStore.members(R)`

- **意圖**：防止成功落子被當成同步續期

- **前置條件**：Fixture「存取一手」；T+4 秒仍雙方在線。

- **輸入**：小華送 `OnlineRoomStore.play(R,H2,O6,Q6,G,2,2,T+4秒)`。

- **觀測通道**：Played 及 `OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：第 2 手確認，位置為欄 2 第 1 列、黃，下一手為小明。

- **必須不變**：兩人 lastSeenAt 仍為 T，席位與原棋步保持。

- **預期 Red**：棋步正確但小華 lastSeenAt 寫成 T+4 秒。

- **需求依據**：FR-005、FR-010



#### DB-09 落子：到期者遇在線對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取空局」；T 指定小華先手並持 H2 呼叫 `OnlineRoomStore.play(R,H2,O5,Q5,G,1,1,T)`，再以雙方 `OnlineRoomStore.sync` 在 T 確認在線。 到期者小明的最後在線 T，小華 T+26 秒。 T+26 秒僅小華先以原身分執行同步。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.play(R,H1,O6,Q6,G,2,2,T+30秒)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：公開呼叫拒絕該手，沒有已確認的棋步。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只有呼叫回傳的結果正確，首讀仍為 in_progress；沒有其他寫入者可以使非同步命令自行補正。

- **需求依據**：FR-010、FR-016、US2-4



#### DB-10 落子：到期者遇可續局的暫離對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取空局」；T 指定小華先手並持 H2 呼叫 `OnlineRoomStore.play(R,H2,O5,Q5,G,1,1,T)`，再以雙方 `OnlineRoomStore.sync` 在 T 確認在線。 先於 T+20 秒僅小華同步。小明最後在線 T，小華 T+20 秒。 T+20 秒僅小華先以原身分執行同步。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.play(R,H1,O6,Q6,G,2,2,T+30秒)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：公開呼叫拒絕該手，沒有已確認的棋步。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。

- **需求依據**：FR-010、FR-016、US2-4



#### DB-11 落子：到期者遇同時到期對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取空局」；T 指定小華先手並持 H2 呼叫 `OnlineRoomStore.play(R,H2,O5,Q5,G,1,1,T)`，再以雙方 `OnlineRoomStore.sync` 在 T 確認在線。 兩人最後在線皆 T，期間沒有同步。 兩人都不再同步。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.play(R,H1,O6,Q6,G,2,2,T+30秒)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：公開呼叫拒絕該手，沒有已確認的棋步。 保存 result=void、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只有呼叫回傳的結果正確，首讀仍為 in_progress；沒有其他寫入者可以使非同步命令自行補正。

- **需求依據**：FR-010、FR-016、US2-4



#### DB-12 落子：仍在線者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取計時局」；發起者為小華且輪到他；他最後在線 T+26 秒，小明為 T。 使用獨立 Store 資料存取環境。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.play(R,H2,O6,Q6,G,2,2,T+30秒)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：公開呼叫拒絕該手，沒有已確認的棋步。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只有呼叫回傳的結果正確，首讀仍為 in_progress；沒有其他寫入者可以使非同步命令自行補正。

- **需求依據**：FR-010、FR-016、US2-4



#### DB-13 落子：仍可續局的暫離者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取一手」；先於 T+20 秒僅小華同步。發起者小華最後在線 T+20 秒、小明 T。 使用獨立 Store 資料存取環境。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.play(R,H2,O6,Q6,G,2,2,T+30秒)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：公開呼叫拒絕該手，沒有已確認的棋步。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。

- **需求依據**：FR-010、FR-016、US2-4



#### DB-14 離開：到期者遇在線對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取計時局」；到期者小明的最後在線 T，小華 T+26 秒。 使用獨立 Store 資料存取環境。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.leave(R,H1,O6,Q6,T+30 秒的 Clock)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：公開呼叫拒絕離開且保留原席。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。 首次唯讀的小明有效席仍在。

- **預期 Red**：只有呼叫回傳的結果正確，首讀仍為 in_progress；沒有其他寫入者可以使非同步命令自行補正。

- **需求依據**：FR-010、FR-016、US2-4



#### DB-15 離開：到期者遇可續局的暫離對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取一手」；先於 T+20 秒僅小華同步。小明最後在線 T，小華 T+20 秒。 使用獨立 Store 資料存取環境。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.leave(R,H1,O6,Q6,T+30 秒的 Clock)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：公開呼叫拒絕離開且保留原席。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。 首次唯讀的小明有效席仍在。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。

- **需求依據**：FR-010、FR-016、US2-4



#### DB-16 離開：到期者遇同時到期對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取一手」；兩人最後在線皆 T，期間沒有同步。 使用獨立 Store 資料存取環境。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.leave(R,H1,O6,Q6,T+30 秒的 Clock)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：公開呼叫拒絕離開且保留原席。 保存 result=void、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。 首次唯讀的小明有效席仍在。

- **預期 Red**：只有呼叫回傳的結果正確，首讀仍為 in_progress；沒有其他寫入者可以使非同步命令自行補正。

- **需求依據**：FR-010、FR-016、US2-4



#### DB-17 離開：仍在線者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取計時局」；發起者為小華且輪到他；他最後在線 T+26 秒，小明為 T。 使用獨立 Store 資料存取環境。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.leave(R,H2,O6,Q6,T+30 秒的 Clock)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：離開已確認且席位釋出。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：棋步保持；小明最後在線仍為 T。

- **預期 Red**：只有呼叫回傳的結果正確，首讀仍為 in_progress；沒有其他寫入者可以使非同步命令自行補正。

- **需求依據**：FR-010、FR-016、US2-4



#### DB-18 離開：仍可續局的暫離者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取一手」；先於 T+20 秒僅小華同步。發起者小華最後在線 T+20 秒、小明 T。 使用獨立 Store 資料存取環境。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.leave(R,H2,O6,Q6,T+30 秒的 Clock)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：離開已確認且席位釋出。 保存 result=resignation、勝方=M1，棋步恰好 [(1,1)]。

- **必須不變**：棋步保持；留下者小明最後在線仍為 T。

- **預期 Red**：只有呼叫回傳的結果正確，首讀仍為 in_progress；沒有其他寫入者可以使非同步命令自行補正。

- **需求依據**：FR-010、FR-016、US2-4



#### DB-19 同步：到期者遇在線對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取計時局」；到期者小明的最後在線 T，小華 T+26 秒。 使用獨立 Store 資料存取環境。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.sync(R,H1,T+30 秒的 Clock)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：Membership 對應原成員與等待或終局狀態。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只有呼叫回傳的結果正確，首讀仍為 in_progress；沒有其他寫入者可以使非同步命令自行補正。

- **需求依據**：FR-010、FR-016、US2-4



#### DB-20 同步：到期者遇可續局的暫離對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取一手」；先於 T+20 秒僅小華同步。小明最後在線 T，小華 T+20 秒。 使用獨立 Store 資料存取環境。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.sync(R,H1,T+30 秒的 Clock)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：Membership 對應原成員與等待或終局狀態。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。

- **需求依據**：FR-010、FR-016、US2-4



#### DB-21 同步：到期者遇同時到期對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取一手」；兩人最後在線皆 T，期間沒有同步。 使用獨立 Store 資料存取環境。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.sync(R,H1,T+30 秒的 Clock)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：Membership 對應原成員與等待或終局狀態。 保存 result=void、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只有呼叫回傳的結果正確，首讀仍為 in_progress；沒有其他寫入者可以使非同步命令自行補正。

- **需求依據**：FR-010、FR-016、US2-4



#### DB-22 同步：仍在線者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取計時局」；發起者為小華且輪到他；他最後在線 T+26 秒，小明為 T。 使用獨立 Store 資料存取環境。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.sync(R,H2,T+30 秒的 Clock)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：Membership 對應原成員與等待或終局狀態。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：已確認的一手與兩席不變，小明 lastSeenAt 仍為 T。

- **預期 Red**：只有呼叫回傳的結果正確，首讀仍為 in_progress；沒有其他寫入者可以使非同步命令自行補正。

- **需求依據**：FR-010、FR-016、US2-4



#### DB-23 同步：仍可續局的暫離者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「存取一手」；先於 T+20 秒僅小華同步。發起者小華最後在線 T+20 秒、小明 T。 使用獨立 Store 資料存取環境。 環境段「資料存取」，HTTP 應用停止且無定時寫入。非目標操作與首讀之間無任何同步、定時評估或其他請求。先以 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 保存基線。

- **輸入**：`OnlineRoomStore.sync(R,H2,T+30 秒的 Clock)`

- **觀測通道**：公開回傳或拒絕；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：Membership 對應原成員與等待或終局狀態。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：已確認的一手與兩席不變，小明 lastSeenAt 仍為 T。 被判為勝方的小華原期限內確實同步，lastSeenAt 更新為 T+30 秒。

- **預期 Red**：只有呼叫回傳的結果正確，首讀仍為 in_progress；沒有其他寫入者可以使非同步命令自行補正。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-27 在線的當前玩家在 5 秒門檻看見等待且落子遭拒


- **類型**：TDD Slice

- **介面／seam**：B3、B2、D3／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/moves`

- **意圖**：防止等待重連時仍接受合法輪次落子

- **前置條件**：Fixture「HTTP 一手」；小明自 T 起不送同步；小華是當前玩家。

- **輸入**：T+5 秒小華以 B 同步，接著在同一業務時刻送 `{"operationId":"10000000-0000-4000-8000-000000000031","gameId":"G","turnNumber":2,"columnNumber":2}`。

- **觀測通道**：HTTP 同步及行棋回應；落子後第一讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`

- **預期輸出**：同步 200、status=paused、小明 presence=away；落子 409 GAME_PAUSED。

- **必須不變**：棋步仍只有 (1,1)，結果 in_progress；小明 T、小華 T+5 秒。

- **預期 Red**：同步顯示 paused，落子回 GAME_PAUSED，但首次唯讀已增加第 2 手或刷新小明時間。

- **需求依據**：FR-009、FR-010、US2-2



#### BE-28 可操作對局離開判對手勝


- **類型**：TDD Slice

- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止有效離房只釋位而未裁定認輸

- **前置條件**：Fixture「HTTP 一手」

- **輸入**：T+1 秒小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000032"}`；完成首次唯讀後再以同一憑證及輸入重送。

- **觀測通道**：每次離開回應後第一讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`

- **預期輸出**：兩次 200，room=null 且同一原收據；即刻保存 resignation、勝方 M2；有效席只剩 M2。

- **必須不變**：已確認第 1 手與對手最後在線 T 保持。

- **預期 Red**：收據顯示接受但保存仍為 in_progress。

- **需求依據**：FR-008、FR-010、FR-016、US2-1



#### BE-29 有期限的暫離玩家可在暫停時認輸


- **類型**：TDD Slice

- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止暫離仍有效的身分被當成逾期拒絕離開

- **前置條件**：Fixture「HTTP 計時局」

- **輸入**：T+27 秒小明以 A 送 `{"operationId":"10000000-0000-4000-8000-000000000033"}`，期間不發送其同步。

- **觀測通道**：離房回應，立即讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`

- **預期輸出**：200、room=null，保存 resignation、勝方 M2，且小明不再是有效席。

- **必須不變**：第 1 手棋步、勝方所在席與勝方最後在線 T+26 秒保持。

- **預期 Red**：雖仍未滿 30 秒卻回 RECONNECT_EXPIRED 或未裁定認輸。

- **需求依據**：FR-008、FR-010、US2-1



#### BE-30 重啟後以原憑證恢復公認狀態


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止重啟使已確認的盤面、席位或期限消失

- **前置條件**：Fixture「HTTP 計時局」；第一服務停止後保留原 MySQL，同一時鐘來源。

- **輸入**：T+29.999 秒啟動第二服務後，以 A 同步原 R；再以 X、原房碼嘗試同步及加入。

- **觀測通道**：兩個服務的原成員快照、保存棋譜、房外回應。。重啟後先確認原身分，再試房外，不引入成員變更。

- **預期輸出**：小明 200、status=playing、youMemberId=M1、G 相同；盤面僅欄 1 底列紅，moveCount=1、currentMemberId=M2、結果 in_progress。X 同步 403 ROOM_FORBIDDEN；加入無法取得 M1，加入回 409，錯誤原因依房滿或開局後不可加入的合約分支。

- **必須不變**：同房碼、兩席、已確認棋步與勝方空值保持。

- **預期 Red**：重啟時 G 被重建，或新憑證取回 M1。

- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3



#### BE-31 落子：到期者遇在線對手


- **類型**：TDD Slice

- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 空局」；以小華作為指定先手，T 持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000015","gameId":"G","turnNumber":1,"columnNumber":1}`，再以雙方 `POST /api/online/rooms/{roomId}/sync` 在 T 確認在線。 到期者小明的最後在線 T，小華 T+26 秒。 T+26 秒僅小華先以原身分執行同步。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"10000000-0000-4000-8000-000000000034","gameId":"G","turnNumber":2,"columnNumber":2}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-32 落子：到期者遇可續局的暫離對手


- **類型**：TDD Slice

- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 空局」；以小華作為指定先手，T 持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000015","gameId":"G","turnNumber":1,"columnNumber":1}`，再以雙方 `POST /api/online/rooms/{roomId}/sync` 在 T 確認在線。 先於 T+20 秒僅小華同步。小明最後在線 T，小華 T+20 秒。 T+20 秒僅小華先以原身分執行同步。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"10000000-0000-4000-8000-000000000034","gameId":"G","turnNumber":2,"columnNumber":2}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-33 落子：到期者遇同時到期對手


- **類型**：TDD Slice

- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 空局」；以小華作為指定先手，T 持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000015","gameId":"G","turnNumber":1,"columnNumber":1}`，再以雙方 `POST /api/online/rooms/{roomId}/sync` 在 T 確認在線。 兩人最後在線皆 T，期間沒有同步。 兩人都不再同步。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"10000000-0000-4000-8000-000000000034","gameId":"G","turnNumber":2,"columnNumber":2}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=void、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-34 落子：仍在線者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 計時局」；發起者為小華且輪到他；他最後在線 T+26 秒，小明為 T。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"10000000-0000-4000-8000-000000000034","gameId":"G","turnNumber":2,"columnNumber":2}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：409 GAME_FINISHED。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-35 落子：仍可續局的暫離者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止落子以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 一手」；先於 T+20 秒僅小華同步。發起者小華最後在線 T+20 秒、小明 T。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/moves`，`{"operationId":"10000000-0000-4000-8000-000000000034","gameId":"G","turnNumber":2,"columnNumber":2}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：409 GAME_PAUSED；保存 result=in_progress、勝方空，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-36 離開：到期者遇在線對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 計時局」；到期者小明的最後在線 T，小華 T+26 秒。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"10000000-0000-4000-8000-000000000035"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。 首次唯讀的小明有效席仍在。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-37 離開：到期者遇可續局的暫離對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 一手」；先於 T+20 秒僅小華同步。小明最後在線 T，小華 T+20 秒。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"10000000-0000-4000-8000-000000000035"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。 首次唯讀的小明有效席仍在。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-38 離開：到期者遇同時到期對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 一手」；兩人最後在線皆 T，期間沒有同步。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"10000000-0000-4000-8000-000000000035"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=void、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。 首次唯讀的小明有效席仍在。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-39 離開：仍在線者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 計時局」；發起者為小華且輪到他；他最後在線 T+26 秒，小明為 T。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"10000000-0000-4000-8000-000000000035"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：200，room=null；離開後仍保留先行判定的 timeout。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：棋步保持；小明最後在線仍為 T。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-40 離開：仍可續局的暫離者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止離開以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 一手」；先於 T+20 秒僅小華同步。發起者小華最後在線 T+20 秒、小明 T。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/leave`，`{"operationId":"10000000-0000-4000-8000-000000000035"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：200，room=null；原席合法離開，收據為認輸。 保存 result=resignation、勝方=M1，棋步恰好 [(1,1)]。

- **必須不變**：棋步保持；留下者小明最後在線仍為 T。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-41 同步：到期者遇在線對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 計時局」；到期者小明的最後在線 T，小華 T+26 秒。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/sync`，無 body。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：200；原席；status=finished、canAct=false、下一手為空。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-42 同步：到期者遇可續局的暫離對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 一手」；先於 T+20 秒僅小華同步。小明最後在線 T，小華 T+20 秒。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/sync`，無 body。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：200；原席；status=paused、canAct=false。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-43 同步：到期者遇同時到期對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 一手」；兩人最後在線皆 T，期間沒有同步。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/sync`，無 body。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：200；原席；status=finished、canAct=false、下一手為空。 保存 result=void、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-44 同步：仍在線者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 計時局」；發起者為小華且輪到他；他最後在線 T+26 秒，小明為 T。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/sync`，無 body。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：200；原席；status=finished、下一手為空。 當前返回者可以於期限內完成此次原身分同步，勝方為小華。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：已確認的一手與兩席不變，小明 lastSeenAt 仍為 T。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-45 同步：仍可續局的暫離者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止同步以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 一手」；先於 T+20 秒僅小華同步。發起者小華最後在線 T+20 秒、小明 T。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/sync`，無 body。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：200；原席；status=finished、下一手為空。 當前返回者可以於期限內完成此次原身分同步，勝方為小華。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：已確認的一手與兩席不變，小明 lastSeenAt 仍為 T。 被判為勝方的小華原期限內確實同步，lastSeenAt 更新為 T+30 秒。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。

- **需求依據**：FR-010、FR-016、US2-4



#### BE-46 期限生效的請求先裁定逾時再處理原本致勝棋步


- **類型**：TDD Slice

- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止一手合法得勝的棋步搶在已生效的重連期限前裁定

- **前置條件**：Fixture「HTTP 空局」；小明先手，在 T 完成 1,2,1,2,1,2 並同時確認在線；T+26 秒只由輪到的小明同步。各子例使用獨立房。

- **輸入**：T+29.999 秒與 T+30 秒各由小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000042","gameId":"G","turnNumber":7,"columnNumber":1}`。前一組在 T+29 秒先讓小華同步返回，另一組小華維持最後在線 T，因而於 T+30 秒確切到期。

- **觀測通道**：HTTP 落子回應，依 `OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：前一組雙方在線而可下第七手，200，保存七手 connect_four、M1；後一組期限已生效，409 GAME_FINISHED，保存六手 timeout、M1。

- **必須不變**：每組前六手順序均不變；後一組小華的原最後在線仍 T。

- **預期 Red**：後一組勝方相同但結果為 connect_four 且第七手已保存。

- **需求依據**：FR-005、FR-006、FR-010、FR-016、US2-4



#### BE-47 原本成功的落子重送不續期或覆裁


- **類型**：TDD Slice

- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止重播原棋步時回寫已確認的終局

- **前置條件**：Fixture「HTTP 計時局」；T+30 秒小華先同步確認 timeout、勝方小華並先唯讀保存狀態。

- **輸入**：T+31 秒小明以 A 重送第一次合法落子 `{"operationId":"10000000-0000-4000-8000-000000000015","gameId":"G","turnNumber":1,"columnNumber":1}`。

- **觀測通道**：重送 HTTP 回應及 `OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。

- **預期輸出**：無新棋步或成員續期。回傳原收據時棋步仍為該原始第 1 手，當前房間終局也不被原收據取代。

- **必須不變**：G、唯一的棋步、timeout 及 M2 勝與兩席最後在線保持。

- **預期 Red**：重送回原收據但存檔增加棋步、被改判或把小明最後在線更新到 T+31 秒。

- **需求依據**：FR-005、FR-010、FR-015、FR-016



#### BE-48 先到期時維持等待，尚可續局者回來後勝出


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止第一人到期就替尚未在線的對手提前裁定

- **前置條件**：Fixture「HTTP 一手」；小華 T+20 秒同步後兩人離線。

- **輸入**：T+30 秒小明持 A 同步。完成唯讀觀測後，T+31 秒小華持 B 同步。

- **觀測通道**：兩次 HTTP 回應，每次 `OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。 同步前只保留指定時間操作，不用第二個同步作首次觀測。

- **預期輸出**：首次 200 paused、canAct=false，保存 in_progress、無勝方，小明時間仍 T。其次 200 finished，保存 timeout、M2 勝，小華時間 T+31 秒。

- **必須不變**：棋局及第 1 手保持。

- **預期 Red**：第一個回應或同點的保存結果已顯示 M2 獲勝。

- **需求依據**：FR-010、FR-015、US2-4



#### BE-49 先到期後另一席正好到期便作廢


- **類型**：TDD Slice

- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止已逾期返回把原本應作廢的對局變成勝負

- **前置條件**：Fixture「HTTP 一手」；小華 T+20 秒同步後離線。

- **輸入**：小明在 T+30 秒先同步；觀測後小華在 T+50 秒同步，兩人不送中間請求。

- **觀測通道**：兩次 HTTP 回應，各次後 `OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。 同步前只保留指定時間操作，不用第二個同步作首次觀測。

- **預期輸出**：首次 200 paused、保存 in_progress；其次 200 finished，game.result 與保存結果皆 void，勝方與下一手為空，canAct=false。

- **必須不變**：第 1 手、最後在線 T 與 T+20 秒保持。

- **預期 Red**：到第二次同步時小華獲勝，或在線時間被寫為 T+50 秒。

- **需求依據**：FR-010、FR-015、FR-016、US2-4



#### BE-50 確認後續動作不能重判實際終局


- **類型**：TDD Slice

- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止已確認連四被後續認輸覆寫

- **前置條件**：Fixture「HTTP 直四終局」

- **輸入**：小華在 T+1 秒持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000037"}`；先唯讀，至 T+31 秒再由小明以原憑證同步。

- **觀測通道**：離開回應後先讀 `OnlineRoomStore.savedGame(R)`，然後推進到 T+31 秒並同步，回應後再讀 `OnlineRoomStore.savedGame(R)`。

- **預期輸出**：離房 200、room=null；小明同步 200、status=finished。

- **必須不變**：兩次保存結果仍 connect_four、M1 勝、G 與完整七手維持。

- **預期 Red**：離房後保存變為 resignation 或後續同步變為 timeout。

- **需求依據**：FR-006、FR-008、FR-010、FR-015、FR-016



#### BE-51 最後一手先提交時保留連四


- **類型**：TDD Slice

- **介面／seam**：B2、B3、D2／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止後來的合法離開覆寫已提交的最後一手

- **前置條件**：Fixture「HTTP 空局」；前六手依序 1,2,1,2,1,2。

- **輸入**：小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000038","gameId":"G","turnNumber":7,"columnNumber":1}`；收到確認後先唯讀，再由小華持 B 離開 `{"operationId":"10000000-0000-4000-8000-000000000039"}`。

- **觀測通道**：兩次回應與每次回應後第一個 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：落子 200 且已保存 connect_four、M1；後續離開 200、room=null。

- **必須不變**：第二次保存的 G、七手、連四結果與原勝方維持。

- **預期 Red**：兩請求都成功，但只在最後一次讀取時變成 resignation。

- **需求依據**：FR-006、FR-008、FR-015、FR-016



#### BE-52 認輸先提交時拒絕原本能成勝的落子


- **類型**：TDD Slice

- **介面／seam**：B2、B3、D2／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止行棋覆寫已保存的認輸

- **前置條件**：Fixture「HTTP 空局」；前六手依序 1,2,1,2,1,2，小明輪到。

- **輸入**：小華持 B 先離開 `{"operationId":"10000000-0000-4000-8000-000000000040"}`；等待確認並先唯讀，再由未離開的小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000041","gameId":"G","turnNumber":7,"columnNumber":1}`。

- **觀測通道**：兩次 HTTP 回應與各次首次 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：首個 200 且保存 resignation、M1；其次 409 GAME_FINISHED。

- **必須不變**：六手盤面與 resignation、M1 保持。

- **預期 Red**：落子增加第 7 手或把 resignation 改成 connect_four。

- **需求依據**：FR-005、FR-008、FR-015、FR-016



#### FE-08 先下一手再隔離原頁並依期限處理


- **類型**：Acceptance Journey

- **介面／seam**：F2、F3、B3、D2／斷線與原分頁重整

- **意圖**：防止網路中斷後無法在原分頁保住確認對局

- **前置條件**：Fixture「兩頁一手」；三組獨立對局，環境段「斷線」可控制時間及各分頁的連線。

- **輸入**：
  1. 在既有一手的三組對局隔離小明頁，讓小華仍可同步，推到小明最後在線+5 秒。
  2. 第 1 組在小明最後在線+29 秒恢復連線並重整小明原分頁；小華持續在線。
  3. 第 2 組小華持續在線，讓小明滿 30 秒才恢復原頁。
  4. 第 3 組使雙方最後確認在線是同一 T，讓兩人都滿 30 秒再恢復原頁。

- **觀測通道**：兩頁可見的房碼、席位、棋子、手數、回合、等待與裁定提示，並保留 HTTP 同步回應辨識連線及生效時間。

- **預期輸出**：
  1. 小華看到「等待重連」與原一手棋，欄按鈕停用。
  2. 原分頁回到同房同席；兩頁一手相同，輪到小華且可落子。
  3. 小華看到小華獲勝，並顯示「對手重連已逾時」，雙方棋盤鎖定，仍是 1 手。
  4. 兩頁看到「對局作廢。雙方重連均已逾時」，棋盤鎖定。

- **必須不變**：各組的原房和第一手棋維持。

- **預期 Red**：第一組小明重整後得到新席位，或第 2 組逾期後仍可行棋。

- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4



#### FE-09 離房確認後對手看到認輸結果


- **類型**：TDD Slice

- **介面／seam**：F3／離房與終局

- **意圖**：防止認輸已確認但對手仍能落子

- **前置條件**：Fixture「兩頁一手」

- **輸入**：小華點「離開房間」，確認「離開將判為認輸」。

- **觀測通道**：小華的確認對話框、小明頁的結果與欄按鈕。

- **預期輸出**：確認前顯示離開將判為認輸；確認後小明頁顯示小明獲勝、小華認輸，且七欄停用。

- **必須不變**：小明頁仍顯示 1 手，紅棋仍在底列欄 1。

- **預期 Red**：對手仍顯示可落子的棋盤。

- **需求依據**：FR-008、US2-1



### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：兩名房內玩家與一名訪客驗證訊息及重整後順序。 由 FE-10 驗證。

#### BE-53 發訊息不改動同房棋局


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`

- **意圖**：防止已確認訊息未進入同房清單

- **前置條件**：Fixture「HTTP 一手」；T+4 秒，雙方仍在線。

- **輸入**：小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000051","messageText":"你好"}`；再由小華持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000052","messageText":"加油"}`。

- **觀測通道**：送出回應、兩原席的 GET 清單；兩次送出後各先讀 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)`

- **預期輸出**：各 200，清單依序為 (1,M1,小明,你好)、(2,M2,小華,加油)；兩頁身分取得的資料相同。

- **必須不變**：G、原棋步、手數、下一手 M2、結果 in_progress 及兩人最後在線 T 保持。

- **預期 Red**：收到 200 且清單正確，但唯讀看到發訊者 lastSeenAt=T+4 秒；或小華清單缺第二則訊息。

- **需求依據**：FR-010、FR-012、FR-015、SC-005、US3-1



#### BE-54 讀取訊息不刷新最後在線


- **類型**：TDD Slice

- **介面／seam**：B4、D3／`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.members(R)`

- **意圖**：防止訊息 GET 把暫離的原席當成返回

- **前置條件**：Fixture「HTTP 一則訊息」；於 T+5 秒雙方未同步。

- **輸入**：小華持 B 讀訊息 GET。

- **觀測通道**：讀取回應及回應完畢後第一個 `OnlineRoomStore.members(R)`、`OnlineRoomStore.savedGame(R)`

- **預期輸出**：200，訊息清單恰好 (1,M1,小明,你好)。

- **必須不變**：兩人最後在線仍為 T。棋步與裁定保持。

- **預期 Red**：清單正確但小華 lastSeenAt 被改成 T+5 秒。

- **需求依據**：FR-010、FR-012



#### BE-55 房外訪客讀取遭拒絕


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`

- **意圖**：防止房外訪客讀取突破訊息邊界

- **前置條件**：Fixture「HTTP 一則訊息」

- **輸入**：T+1 秒由小美持 X呼叫 `GET /api/online/rooms/{roomId}/messages` 無 body

- **觀測通道**：HTTP 回應；以小華原憑證 GET，並用 `OnlineRoomStore.savedGame(R)` 與 `OnlineRoomStore.members(R)` 讀回保存值。

- **預期輸出**：403，code=ROOM_FORBIDDEN，可理解的繁中提示；禁止回應包含房內訊息或房況。

- **必須不變**：原訊息 (1,M1,小明,你好) 的內容及次序、棋步、裁定與兩席最後在線 T 維持。

- **預期 Red**：拒絕仍回傳原訊息，或在清單新增不合規訊息。

- **需求依據**：FR-013、US3-2、FR-016



#### BE-56 房外訪客寫入遭拒絕


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`

- **意圖**：防止房外訪客寫入突破訊息邊界

- **前置條件**：Fixture「HTTP 一則訊息」

- **輸入**：T+1 秒由小美持 X呼叫 `POST /api/online/rooms/{roomId}/messages` `{"operationId":"10000000-0000-4000-8000-000000000053","messageText":"偷看"}`

- **觀測通道**：HTTP 回應；以小華原憑證 GET，並用 `OnlineRoomStore.savedGame(R)` 與 `OnlineRoomStore.members(R)` 讀回保存值。

- **預期輸出**：403，code=ROOM_FORBIDDEN，可理解的繁中提示；禁止回應包含房內訊息或房況。

- **必須不變**：原訊息 (1,M1,小明,你好) 的內容及次序、棋步、裁定與兩席最後在線 T 維持。

- **預期 Red**：拒絕仍回傳原訊息，或在清單新增不合規訊息。

- **需求依據**：FR-013、US3-2、FR-016



#### BE-57 純空白遭拒絕


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`

- **意圖**：防止純空白突破訊息邊界

- **前置條件**：Fixture「HTTP 一則訊息」

- **輸入**：T+1 秒由小明持 A呼叫 `POST /api/online/rooms/{roomId}/messages` `{"operationId":"10000000-0000-4000-8000-000000000054","messageText":"  "}`

- **觀測通道**：HTTP 回應；以小華原憑證 GET，並用 `OnlineRoomStore.savedGame(R)` 與 `OnlineRoomStore.members(R)` 讀回保存值。

- **預期輸出**：400，code=MESSAGE_BLANK，可理解的繁中提示；禁止回應包含房內訊息或房況。

- **必須不變**：原訊息 (1,M1,小明,你好) 的內容及次序、棋步、裁定與兩席最後在線 T 維持。

- **預期 Red**：拒絕仍回傳原訊息，或在清單新增不合規訊息。

- **需求依據**：FR-013、US3-2



#### BE-58 超過 100 碼位遭拒絕


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`

- **意圖**：防止超過 100 碼位突破訊息邊界

- **前置條件**：Fixture「HTTP 一則訊息」

- **輸入**：T+1 秒由小明持 A 用 `{"operationId":"10000000-0000-4000-8000-000000000055"}` 加 messageText，該值為連續 101 個 😀，不含空格。

- **觀測通道**：HTTP 回應；以小華原憑證 GET，並用 `OnlineRoomStore.savedGame(R)` 與 `OnlineRoomStore.members(R)` 讀回保存值。

- **預期輸出**：400，code=MESSAGE_TOO_LONG，可理解的繁中提示；禁止回應包含房內訊息或房況。

- **必須不變**：原訊息 (1,M1,小明,你好) 的內容及次序、棋步、裁定與兩席最後在線 T 維持。

- **預期 Red**：拒絕仍回傳原訊息，或在清單新增不合規訊息。

- **需求依據**：FR-013、US3-2



#### BE-59 以 Unicode 碼位接受 100 字


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`

- **意圖**：防止以 UTF-16 單元錯誤拒絕合法長度

- **前置條件**：Fixture「HTTP 一則訊息」

- **輸入**：小明持 A 在各自重建的對局送 `{"operationId":"10000000-0000-4000-8000-000000000056"}` 加 messageText，內容分別為連續 99、100 個 😀，沒有空格。

- **觀測通道**：HTTP 收據及小華 GET 的訊息清單。

- **預期輸出**：兩組各為 200，序號 2、暱稱小明，還原出的 Unicode 碼位依序恰是 99、100 個 😀。

- **必須不變**：序號 1 的原訊息不變。

- **預期 Red**：100 個 😀 被拒絕 MESSAGE_TOO_LONG。

- **需求依據**：FR-012、FR-013



#### BE-60 失去送出回應並重送仍只增加一訊息


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`

- **意圖**：防止未收到回應時重送增加重複訊息

- **前置條件**：Fixture「HTTP 一則訊息」

- **輸入**：小華送 `{"operationId":"10000000-0000-4000-8000-000000000057","messageText":"再一手"}`；服務完成回應、但尚未交付發送頁時阻斷交付，先用小明 GET 讀到序號 2，再以同一 B 及 body 重送。

- **觀測通道**：第一次服務回應的收據、小明在重送前唯讀取得的清單、第二次收據、兩個原席 GET。

- **預期輸出**：相同收據、序號 2，列表只有原訊息及 (2,M2,小華,再一手) 各一次。

- **必須不變**：原序號 1 內容與原作者相同。

- **預期 Red**：同一 body 追加序號 3。

- **需求依據**：FR-012、FR-015、FR-016



#### BE-61 不同玩家並發各得到唯一序號


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`

- **意圖**：防止同房兩次同時送出使用相同訊息序號

- **前置條件**：Fixture「HTTP 一則訊息」

- **輸入**：小明持 A 送 `{"operationId":"10000000-0000-4000-8000-000000000058","messageText":"紅"}`，小華持 B 送 `{"operationId":"10000000-0000-4000-8000-000000000059","messageText":"黃"}`，從獨立連線並發。

- **觀測通道**：兩份收據與兩原席在兩次完成後的 GET 清單。

- **預期輸出**：皆 200；兩份收據序號集合恰為 {2,3}，各配對正確作者與原文字；兩份 GET 依收據序號升序，順序完全相同。

- **必須不變**：原序號 1 在首位及內容相同。

- **預期 Red**：兩個回應皆分配序號 2。

- **需求依據**：FR-012、FR-015、FR-016



#### BE-62 等候、對局與終局都能讀取已確認訊息


- **類型**：TDD Slice

- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`

- **意圖**：防止終局隱去歷史訊息

- **前置條件**：Fixture「雙人等候房」

- **輸入**：等候時小明送 `{"operationId":"10000000-0000-4000-8000-000000000060","messageText":"開局吧"}`；兩人準備後走七手欄 1、2 交替，小華於終局送 `{"operationId":"10000000-0000-4000-8000-000000000061","messageText":"好局"}`，原成員讀取。

- **觀測通道**：各送出回應與原成員 GET 清單，最後再由原席同步。

- **預期輸出**：兩次送出 200；終局 GET 與同步中的排序恰好是 (1,M1,小明,開局吧)、(2,M2,小華,好局)；同步仍為七手小明勝。

- **必須不變**：第 1 則的序號及原文維持，終局後棋步與裁定保持。

- **預期 Red**：終局只讀到第二則訊息，歷史訊息消失。

- **需求依據**：FR-012、FR-015



#### BE-63 發訊息：到期者遇在線對手


- **類型**：TDD Slice

- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止發訊息以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 計時局」；到期者小明的最後在線 T，小華 T+26 秒。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"10000000-0000-4000-8000-000000000036","messageText":"仍在"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。 棋局與在線時間讀完後才以仍有會籍的原席用 GET /api/online/rooms/{roomId}/messages 讀訊息。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。 訊息列表保持為空。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。 若回拒絕，訊息清單仍可能被錯誤新增。

- **需求依據**：FR-010、FR-016、US2-4、FR-013



#### BE-64 發訊息：到期者遇可續局的暫離對手


- **類型**：TDD Slice

- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止發訊息以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 一手」；先於 T+20 秒僅小華同步。小明最後在線 T，小華 T+20 秒。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"10000000-0000-4000-8000-000000000036","messageText":"仍在"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。 棋局與在線時間讀完後才以仍有會籍的原席用 GET /api/online/rooms/{roomId}/messages 讀訊息。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。 訊息列表保持為空。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。 若回拒絕，訊息清單仍可能被錯誤新增。

- **需求依據**：FR-010、FR-016、US2-4、FR-013



#### BE-65 發訊息：到期者遇同時到期對手


- **類型**：TDD Slice

- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止發訊息以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 一手」；兩人最後在線皆 T，期間沒有同步。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小明持 A 送 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"10000000-0000-4000-8000-000000000036","messageText":"仍在"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。 棋局與在線時間讀完後才以仍有會籍的原席用 GET /api/online/rooms/{roomId}/messages 讀訊息。

- **預期輸出**：403 RECONNECT_EXPIRED。 保存 result=void、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。 訊息列表保持為空。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。 若回拒絕，訊息清單仍可能被錯誤新增。

- **需求依據**：FR-010、FR-016、US2-4、FR-013



#### BE-66 發訊息：仍在線者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止發訊息以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 計時局」；發起者為小華且輪到他；他最後在線 T+26 秒，小明為 T。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"10000000-0000-4000-8000-000000000036","messageText":"仍在"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。 棋局與在線時間讀完後才以仍有會籍的原席用 GET /api/online/rooms/{roomId}/messages 讀訊息。

- **預期輸出**：200；同一房訊息新增一則「仍在」，棋局未被訊息改寫。 保存 result=timeout、勝方=M2，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 原本 in_progress，應有裁定尚未保存。 若回拒絕，訊息清單仍可能被錯誤新增。

- **需求依據**：FR-010、FR-016、US2-4、FR-012



#### BE-67 發訊息：仍可續局的暫離者遇到期對手


- **類型**：TDD Slice

- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(R)`

- **意圖**：防止發訊息以過時的在線狀態處理此角色的請求

- **前置條件**：Fixture「HTTP 一手」；先於 T+20 秒僅小華同步。發起者小華最後在線 T+20 秒、小明 T。 使用 HTTP 整合服務；先讀取 `OnlineRoomStore.savedGame(R)`、`OnlineRoomStore.members(R)` 作基準；關閉玩家端輪詢，只發送明列操作，保留部署預設的排程風險。

- **輸入**：T+30 秒由小華持 B 送 `POST /api/online/rooms/{roomId}/messages`，`{"operationId":"10000000-0000-4000-8000-000000000036","messageText":"仍在"}`。

- **觀測通道**：HTTP 回應；`OnlineRoomStore.savedGame(R)` 及 `OnlineRoomStore.members(R)`，皆在命令完成後、任何同步或下一次寫入前讀取。 棋局與在線時間讀完後才以仍有會籍的原席用 GET /api/online/rooms/{roomId}/messages 讀訊息。

- **預期輸出**：200；同一房訊息新增一則「仍在」，棋局未被訊息改寫。 保存 result=in_progress、勝方=null，棋步恰好 [(1,1)]。

- **必須不變**：兩席最後在線維持請求前的值；已確認棋步保持。

- **預期 Red**：只看回應符合預期，但首次唯讀讀到 提前裁定終局或重設了最後在線時間。 若回拒絕，訊息清單仍可能被錯誤新增。

- **需求依據**：FR-010、FR-016、US2-4、FR-012



#### BE-68 同一資料庫重啟後讀回原房順序及終局


- **類型**：TDD Slice

- **介面／seam**：B4、D4、B3／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/sync`

- **意圖**：防止重啟後歷史訊息與棋局在原房斷開

- **前置條件**：Fixture「HTTP 一則訊息」；小華另外送 `{"operationId":"10000000-0000-4000-8000-000000000062","messageText":"加油"}`，完成原先駐留位置的第 2 手到第 7 手，欄序 2,1,2,1,2,1 至小明勝。

- **輸入**：停用第一服務後對同一 MySQL 啟動新服務；T+4 秒以原 B 先 GET，再同步同 R。

- **觀測通道**：GET、同步回應與重啟後 `OnlineRoomStore.savedGame(R)`

- **預期輸出**：兩個回應均 200。GET 依序為 (1,M1,小明,你好)、(2,M2,小華,加油)；同步回原席 M2、同 R/G，顯示同序訊息與 connect_four、M1 勝、原七手。

- **必須不變**：棋譜與最後裁定、兩則訊息的識別、作者、次序及內容保持。

- **預期 Red**：重啟後仍顯示勝方，卻只讀回第二則訊息。

- **需求依據**：FR-011、FR-012、FR-015、SC-004



#### FE-10 兩位原席與房外訪客驗訊息及重整


- **類型**：Acceptance Journey

- **介面／seam**：F4、B4／送出、讀取、房外限制及重整

- **意圖**：防止原分頁重整後丟失有序的房內聊天

- **前置條件**：Fixture「兩頁一手」；另開獨立的小美頁，只有房碼。

- **輸入**：
  1. 小明輸入「你好」並送出。
  2. 小華輸入「加油」並送出。
  3. 小明重整原分頁。
  4. 小美從房外試讀並試送「偷看」。

- **觀測通道**：兩個原成員頁面及房外頁的訊息、作者、回合與盤面；房外讀寫 HTTP 回應。

- **預期輸出**：
  1. 兩頁顯示一則小明的「你好」。
  2. 兩頁都按小明「你好」、小華「加油」的順序顯示。
  3. 重整原席仍看到相同兩則、相同順序及相同棋局。
  4. 房外讀寫回 403 ROOM_FORBIDDEN，畫面顯示「僅房內玩家可讀取或傳送訊息」或於房外沒有聊天控制，看到此房 0 則；兩原頁仍只有兩則。

- **必須不變**：第一手仍為欄 1 底列紅、moveCount=1，下一手小華。

- **預期 Red**：重整後第二則移到首位，或小美可取得任一則原訊息。

- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2



#### FE-11 標記符號以原樣文字顯示


- **類型**：TDD Slice

- **介面／seam**：F4／訊息清單

- **意圖**：防止字串中的標記被畫面解析為格式

- **前置條件**：Fixture「兩頁一手」

- **輸入**：小明傳送 `<b>將軍</b>`，小華讀取訊息。

- **觀測通道**：小華頁上的可見字串及訊息內容的 DOM 文字。

- **預期輸出**：恰好顯示字串 `<b>將軍</b>`，內容中沒有由該訊息產生的 b 元素。

- **必須不變**：發訊前的一手、輪替保持。

- **預期 Red**：頁面只顯示粗體「將軍」。

- **需求依據**：FR-014、US3-3



#### FE-12 不合規內容顯示原因並保留草稿


- **類型**：TDD Slice

- **介面／seam**：F4／聊天室驗證

- **意圖**：防止訊息拒絕令使用者失去修正草稿的機會

- **前置條件**：Fixture「兩頁一手」

- **輸入**：各自重建，輸入兩個空格、或 101 個「好」並嘗試送出。

- **觀測通道**：輸入區提示、仍可見的草稿與兩頁訊息清單。

- **預期輸出**：兩組分別顯示「請輸入訊息」、「訊息最多 100 字」，草稿仍與輸入逐字相同。

- **必須不變**：兩房各自原訊息清單與棋步不變。

- **預期 Red**：提示有顯示，但草稿被清空。

- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 成功確認後 2 秒內對手看到棋步與新回合 | 前端 TDD Slice | FE-07 | 規格給的是單次固定上限，直接斷言單次延遲。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、DB-02、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-02、BE-03、BE-04、BE-05、BE-25、FE-02 |
| FR-003 | US1 | DB-03、BE-06、BE-07、FE-01 |
| FR-004 | US1 | BE-08、BE-09、FE-01、FE-03、FE-07 |
| FR-005 | US1、US2 | DB-04、BE-08、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、FE-01、DB-08、BE-46、BE-47、BE-52 |
| FR-006 | US1、US2 | BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、FE-01、BE-46、BE-50、BE-51 |
| FR-007 | US1 | BE-24、BE-25 |
| FR-008 | US2 | BE-28、BE-29、BE-50、BE-51、BE-52、FE-09 |
| FR-009 | US2 | DB-05、BE-27、FE-08 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、DB-23、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50、FE-08、BE-53、BE-54、BE-63、BE-64、BE-65、BE-66、BE-67 |
| FR-011 | US2、US3 | DB-06、BE-30、FE-08、BE-68 |
| FR-012 | US3 | BE-53、BE-54、BE-59、BE-60、BE-61、BE-62、BE-66、BE-67、BE-68、FE-10 |
| FR-013 | US3 | BE-55、BE-56、BE-57、BE-58、BE-59、BE-63、BE-64、BE-65、FE-10、FE-12 |
| FR-014 | US3 | FE-11 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、DB-06、DB-07、BE-30、BE-47、BE-48、BE-49、BE-50、BE-51、BE-52、FE-08、BE-53、BE-60、BE-61、BE-62、BE-68、FE-10 |
| FR-016 | US1、US2、US3 | DB-03、DB-04、BE-01、BE-02、BE-05、BE-07、BE-09、BE-10、BE-23、BE-24、BE-26、DB-07、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、DB-23、BE-28、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、BE-49、BE-50、BE-51、BE-52、BE-55、BE-56、BE-60、BE-61、BE-63、BE-64、BE-65、BE-66、BE-67 |
| FR-017 | US1 | FE-04、FE-05 |
| FR-018 | US1 | FE-06 |
| NFR-001 | US1 | FE-07 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-07 |
| SC-003 | US1 | DB-04、BE-10 |
| SC-004 | US2、US3 | DB-06、BE-30、FE-08、BE-68、FE-10 |
| SC-005 | US3 | BE-53、FE-10 |

- FR-016 的並發、收據與交易及 SC-003 由後端直接斷言，畫面僅驗可見流程。FR-017、FR-018、NFR-001、SC-001、SC-002 由瀏覽器量測使用者可見的行為，單獨 HTTP 不測操作與渲染。

## 風險與未涵蓋

- 排程參考在 online 每 1000 毫秒嘗試評估。HTTP 同步與其他合法命令也可補寫；固定業務時鐘只固定門檻。沒有已驗證的 HTTP 排程停用介面、精確提交順序或寫入者訊號，HTTP 案的首讀只證明回應後可見的已提交結果。無法據此證明是 HTTP 命令自行提交。
- `savedGame` 與 `members` 的參考實作為 SELECT，能看盤面、裁定、席位與時間，但沒有房間狀態的獨立唯讀入口。暫停狀態由同步回應與行棋拒絕驗證；無法純唯讀歸因第一次 paused 持久化。D4 無公開 Store/Service 寫入宣告；聊天室期限案例透過 HTTP 並搭配首讀，不能排除背景搶先裁定。
- 技術資料為宣告與摘錄，尚未實測指定 Clock、首手來源、排程接線、缺失的前端測試指令或 Docker 環境。條件競爭的「同時」只驗多請求的外部一致性，缺少可查證的交易鎖交錯與故障注入能力。不能保證雙同步碰巧處理順序、特定 SQL 中斷點或排程失敗回滾路徑。
- 現有參考沒有電腦選欄策略或亂數公平性基準。只驗人機入口、輪流與合法回合，以及指定兩種先手皆可開局。
- UI 指定文案僅按已載入來源逐字比對，動態姓名依成員替換。後端錯誤文案無逐條原文時驗狀態碼、code 與可理解的繁中原因。2 秒只涵蓋本機、兩前景頁且無注入延遲，沒有外網負載或背景分頁量測。
- HTTP 在已裁定後重送仍須保持狀態；期限跨越後同一已成功收據的優先次序未以單一新的錯誤碼斷言。補償和錯誤注入須具公開可控制且可觀測的邊界才可驗出。
