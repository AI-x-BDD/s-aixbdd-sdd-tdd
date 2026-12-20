# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`research.md`、`techstack.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。參考 Java 宣告與查詢摘錄只作能力依據。
- **不納入**：
  - 依規格排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史對局清單。已列編號的需求均有規劃案例。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先建立房間、席位、棋步與同步。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 從既有對局及已確認棋步測試時間、離開與恢復。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 用已驗證的房內身分、棋局與恢復路徑驗證訊息保存。 |

- 每個 User Story 內依序安排資料庫 TDD Slice、後端 TDD Slice、Acceptance Journey、前端 TDD Slice、NFR 驗證。略過沒有案例的類型。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O1、O5、§4–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2、§3.3 O2、§3.4、§4–5 | US1、US2 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O3、§4–5 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` 的建房、join、ready | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` 的 moves、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` 開頭期限規則、sync、leave | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` 的 GET／POST messages、Message | US2、US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` 的 d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` 的 d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` 的 d3_presence | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` 的 d4_messages | US2、US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| --- | --- | --- | --- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5 公開 Store／領域、Spring Boot 真 HTTP、Testcontainers MySQL、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1、F2、F3、F4 | Node test runner、Playwright Chromium 雙頁 | `npm --prefix connect-four/frontend test`、`npm --prefix connect-four/frontend run test:e2e` |

## Seams

| Seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 模式選單、建房、加入、準備與離開 | F1 | 模式入口、座位與準備、可理解的提示 | 交易及收據提交 |
| 兩個獨立頁面的欄按鈕、棋盤、回合與終局 | F2 | 舊回應回退、兩頁狀態及同步延遲 | 背景和請求各自落盤的歸因 |
| 原頁重整、恢復及確認離開 | F3 | 憑證留存、暫停及結果呈現 | 排程與請求間的提交順序 |
| 聊天輸入及清單 | F4 | 訊息順序、純文字呈現、錯誤提示 | 交易鎖及保存歸因 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 身分、准入、準備及收據 | 畫面呈現 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 合法回合、HTTP 拒絕與棋步收據 | 若背景先裁定，僅憑回應無法證明由落子觸發裁定 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 身分、續局與離開的 HTTP 接線 | sync 可能改寫狀態，不能當首次唯讀證據 |
| `GET/POST /api/online/rooms/{roomId}/messages` | B4、D4 | 授權、順序、字數、純文字與重啟後持久化 | 缺少公開獨立聊天寫入，不能排除排程代做裁定 |
| `OnlineRoomStore` 公開的 `registerRoom`、`joinRoom`、`ready`、`members`、`moves`、`savedGame` | D1、D2、D3 | 席位、原始時間、棋步及終局提交後的唯讀證據 | HTTP 授權解析、排程接線、聊天 |
| `OnlineRoomStore` 公開的 `play`、`sync`、`leave`、`assessRooms` | D2、D3 | 只有 Store 接到該操作時的房間交易 | 控制器、Bearer 解析及真實排程的接線 |

- 依 `research.md` §3–4、Store 查詢摘錄及測試環境參考，可在只啟動隔離資料庫、沒有 HTTP context 的執行環境建構 Store。使用 `members`、`savedGame` 或 `moves` 首讀已提交結果。HTTP 整合仍保留，是否能隔離排程待實作驗證。
- 對期限裁定，`play`、`sync`、`leave`、`assessRooms` 和 HTTP 訊息寫入都可能成為寫入者；瀏覽器透過 HTTP 呼叫，Service 的 `play`、`sync`、`leave` 也可能影響結果。候選依下方案例的發起者與期望效果逐一比較。領域 `evaluate`、`checkIn`、`finish`、`resign`、`play` 沒有身份認證與交易，不能證明保存。GET messages 只讀訊息，不能證明期限裁定已保存。來源為 `research.md` §2–4、OpenAPI 開頭與 B2–B4，及 `plan.md` B3 定時評估。
- 參考包含公開宣告與讀取實作摘錄。正式應用各入口按下列案例首次建成，待實作後可執行。

## 測試資料與環境

### 環境

- **資料庫**：依 `research.md` §3–4，真 MySQL 8.4 隔離容器。每案使用新資料庫狀態，啟動後套用遷移。跨重啟只重啟 HTTP，保留案例的資料庫。直接 Store 案例只啟動已遷移的隔離資料庫，不啟動 HTTP、定時排程及其他客戶端。
- **時間**：依 `research.md` §4，後端案例固定業務時鐘為 2026-12-13T00:00:00Z（T0），以案例指定的毫秒推進。前端續局案例以同一業務時鐘與公開操作的完成次序安排。雙頁速度使用實際經過時間。
- **先手**：依 `research.md` §4 固定紅方小明先手。準備另跑一次固定黃方小華，針對先手選擇分支。
- **瀏覽器**：依 `research.md` §2、§4 使用真服務 8194、5194、Chromium 獨立情境，T0 案以該案指定時鐘為準。三個暱稱使用不同分頁憑證。
- **識別值**：HTTP 建房、加入、準備或同步讀到的房間、房碼、會員及棋局識別值供後續引用。操作號 O1、O2 等分別對應 UUID `00000000-0000-4000-8000-000000000001`、尾碼依十進位補零類推。每案先清空資料。直接 Store 案中房 R、紅 M、黃 H、棋局 G 分別使用 O901–O904 的 UUID，房碼用 `K7M4PX`。其憑證雜湊分別為 32 個 01、02、03 十六進位位元組，請求雜湊依操作號取 32 個相同的對應位元組。HTTP 憑證使用三個不同且有效的預先生成高熵測試值。
- **期限前提**：直接 Store 案例在 T0 開局。需要僅一席在線時，由指定席以 sync 在 T0+29s 續期，中間不啟動其他正式寫入者。需要對手仍離線且未到期時，改在 T0+10s 續期。其余席最後確認仍是 T0。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| Store 等候房 | 房 R、小明 M、紅席 | T0 呼叫 registerRoom，輸入 R、K7M4PX、M、小明、紅憑證雜湊、O1 及其請求雜湊 | US1 DB-01 之後 |
| Store 雙席 | 原房加小華 H、黃席、兩席最後確認 T0 | 從 Store 等候房呼叫 joinRoom(K7M4PX,H,小華,黃憑證雜湊,O2,其請求雜湊,T0) | US1 DB-02 之後 |
| Store 空盤 | R，兩席準備、紅方先手 | 從 Store 雙席以紅、黃憑證雜湊分別呼叫 ready，用 O3、O4 與各自請求雜湊、T0、固定紅方。棋局識別取自回傳。 | US1 DB-03 之後 |
| HTTP 等候房 | 小明、紅席及實際房碼 | 紅方 POST rooms：`{"operationId":"O1","nickname":"小明"}` | US1 BE-01 之後 |
| HTTP 雙席 | 同房小明、小華 | 從 HTTP 等候房由黃方 POST join：`{"operationId":"O2","code":"該房碼","nickname":"小華"}` | US1 BE-02 之後 |
| HTTP 空盤 | 已準備、紅先手 | 從 HTTP 雙席依紅、黃順序 POST ready，各用 O3、O4 | US1 BE-03 之後 |
| HTTP 一手 | 紅方在第 1 欄第 1 列、黃方當前第 2 手 | 從 HTTP 空盤由紅方 POST moves，以 O5、實際 gameId、第 1 手、第 1 欄 | US1 BE-04 之後 |
| 雙頁空盤 | 小明、小華獨立頁面，紅方先手 | 按「線上雙人」，小明輸入暱稱並按「建立房間」，小華輸入該房碼和暱稱按「加入房間」，兩頁各按「準備」 | US1 FE-01 之後 |
| 雙頁一手 | 紅方第 1 欄第 1 列，黃方第 2 手 | 從雙頁空盤由小明在第 1 欄落子，兩頁收到第 1 手確認 | US1 FE-01 之後 |
| HTTP 原訊息 | HTTP 一手，小明首則訊息「開始」 | 紅方 POST messages，O6、messageText=`開始` | US3 BE-23 之後 |

## 測試案例

比對方式：

- 「等於」指指定值完全相同。「仍」與「不變」指列出的欄位逐項與輸入前相同。「原收據」指所有欄位相同，允許同一回應的最新快照更新。
- 「恰好」指清單數量與各位置值相同。「只一顆」「同一棋盤」逐格比對 6 列 × 7 欄。欄自左起算，列自底起算，JSON 棋盤由頂列開始。棋序每案重播，沒有棋子以 null 表示。
- 「同房」指房間 ID、房碼一致。「同一席位」指會員 ID 與座位顏色均一致。「沒有訊息」指回應沒有房內訊息欄位或紀錄，畫面無該房訊息。
- 路徑縮寫 rooms 為 `/api/online/rooms`，join 為其 `/join`，其餘為 `/api/online/rooms/{roomId}/<操作>`。O 編號展開為環境定義的 UUID。
- 「輪到」比對本人頁面「輪到你了」、對手頁面「等待對手落子」，及合法欄按鈕的狀態。「鎖盤」指所有欄按鈕停用。「在 2 秒內」以確認回應到對手畫面出現棋子與新回合兩者皆成立的時間差小於或等於 2000 毫秒判定。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：依需求涵蓋表。
- **Independent Test**：由 FE-01 驗證。
