# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[spec.md](spec.md)、[plan.md](plan.md)、[techstack.md](techstack.md)、[research.md](research.md)、[OpenAPI](contracts/openapi.yaml)、[資料模型](data/data-model.dbml)、[UI 規劃](ui/plan.md)。同步無獨立通知介面。
- **不納入**：
  - 依 spec.md 的 Out of Scope，本版排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管和歷史清單；FR、NFR、SC 均列入驗證。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先交付房間、席位、基本同步、合法棋步與雙頁棋盤。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已驗證的原憑證、空盤與一手棋建立期限測試。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用已確認棋局和原分頁返回，沿用期限資料與獨立首讀驗證聊天室。 |

- 依照房間與棋局、期限與原位、原位聊天的依賴開發。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3 O1、O5；§4 房間等候與模式 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2、§4 回合及連四與和局；§5 版本 | US1、US2、US3 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3 O3；§4 等待、恢復、認輸與逾時 | US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3 O4；§4 房外限制；§5 文字 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` 的 createRoom、joinRoom、markReady | US1、US2 | 後端與資料存取 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` 的 playMove、Move、GameSnapshot | US1、US2 | 後端與資料存取 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` 的 syncRoom、leaveRoom、RoomSnapshot 與 description 的提交時點 | US1、US2、US3 | 後端與資料存取 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` 的 sendMessage、listMessages、Message | US3 | 後端與資料存取 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D1、Operation Receipt 唯一鍵及交易說明 | US1～US3 | 後端與資料存取 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D2 的終局、欄序與回合唯一鍵 | US1～US3 | 後端與資料存取 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D3 的 UTC 微秒、先判資格再更新 | US2、US3 | 後端與資料存取 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` D4 的序號、發訊者及同交易 | US3 | 後端與資料存取 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端與資料存取 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test 整合；Testcontainers 真 MySQL 8.4 | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium，獨立頁面接真服務 | `npm --prefix connect-four/frontend run test:e2e` |

測試命令取自 research.md §4。D1～D3 亦直接呼叫已宣告的公開資料存取。D4 使用 B4 觀測順序和持久結果。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端與資料存取

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ------ | ------ | ------ |
| `OnlineRoomStore.registerRoom`、`addMember`、`members` | D1、D3 | 席位未提交、有效席位錯誤、準備或在線時間被誤改 | HTTP 認證映射、對話畫面 |
| `OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame` | D2 | 另一連線讀不到已提交的棋步或裁定 | 誰寫入結果，除非隔離寫入者 |
| `OnlineRoomStore.play`、`leave`、`sync` | D2、D3 | 用原席雜湊執行獨立命令後的棋步、裁定、席位及在線時間 | Bearer 解析、服務到 Store 接線、畫面或 HTTP 錯誤碼 |
| `OnlineRoomStore.assessRooms` | D2、D3 | 計時交易用給定時點提交錯誤結果 | 實際排程有沒有啟用或按時觸發 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1、D2 | 准入、席位競爭、收據、重送與只開一局 | 瀏覽器配置與表單文字 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | 權限、重力、非法手、唯一棋步及結果 | 畫面鎖盤，或排程與請求的歸因 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | 回房權限、時間門檻、認輸、保存及重啟接線 | 排程先後或真實網路斷線的長期延遲 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 訊息權限、驗證、序號、重送及重啟讀回 | 標記是否在畫面當成 HTML；排程和寫入的歸因 |

### 瀏覽器

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ------ | ------ | ------ |
| 模式選單、建房、加入、準備 | F1 | 入房資訊、拒絕提示、原有模式入口 | 資料競爭及原收據 |
| 各欄操作、棋盤、回合和終局畫面 | F2 | 鎖盤、舊快照回退、雙頁同步時間、視覺規格 | 伺服器內哪個操作提交裁定 |
| 離房、斷線與原分頁重整 | F3 | 提示、原席恢復、裁定呈現 | 排程執行順序 |
| 聊天輸入、傳送、列表 | F4 | 原文、順序、房外隔離、錯誤提示 | 寫入鎖及交易中斷點 |

### 受干擾時的公開候選

下列選擇依 [合約說明](contracts/openapi.yaml)、[資料模型](data/data-model.dbml)、[技術研究 §2–4](research.md) 及其連結的公開宣告與讀取摘錄。這些是待建介面。資料存取最早可在各 DB 案例所需方法完成後使用；savedGame 可在 DB-03 後用來讀取已提交棋步及裁定，members 可在 DB-01 後用來核對最後在線。HTTP 與 UI 最早可在各自第一個案例完成後使用。Store 原席以真實的同一憑證雜湊辨識，完整 Bearer 與路由仍由 HTTP 案例驗證。採用該 Store 命令的前提是它依資料模型提交同一棋局交易。公開宣告只證實入口和參數，實際交易效果要由案例首讀驗證。

| 情境與保護效果 | 可改寫結果的候選及選擇 | 首次觀測及保留的整合保護 |
| --- | --- | --- |
| US1 滿房、最後席競爭、準備及等待離房 | 同時 join 只競爭空席，另有 Store joinRoom。registerRoom/createRoom 建另一房，addMember 可直接加入而無相同入房條件。ready 與同名 Store 命令會開局；createGame 直接建棋局，省略準備與身分。leave／Store leave 可清準備及釋位，後續 join 可掩蓋未釋位清理。保留 HTTP，準備與離房的效果在下一個操作前首讀。 | members、savedGame 先讀，之後才補位。同期無玩家同步；T 固定使期限評估不影響等候狀態。相同操作收據及新連線保護遺失寫入和重送。 |
| US1 合法／非法／重送的行棋，連四、和局及不可改判 | HTTP、OnlineRoomService.play、Store play 可推進一手；addMove 只寫棋步，OnlineRoom.play 為規則操作，不具相同授權交易。leave、sync、assessRooms、期限到達時的 messages POST 可另定終局，不能補出合法棋步。控制 T 及房內其他命令後 HTTP 已足以歸因。 | 回應後首讀 savedGame，避免同步把錯誤狀態改判；終局手與後來的新手各驗。 |
| US1 舊回應晚到、同步延遲 | 新的 UI 快照會掩蓋退回舊狀態。畫面由同步、落子回應更新，HTTP／Store 單看 revision 無法執行 UI 的套用操作。保留真雙頁，先觀測新版本、控制後續交付，再交付同房舊回應。 | 首讀小華畫面；如客戶端不送重疊同步，可扣留一個同步與較新的落子回應，固定於同一位頁面接收。成功確認的計時由真回應到對手畫面。 |
| US2 逾期行棋：B 仍在線、B 已過期、B 暫離但在期限，及均到期 | HTTP moves→服務 play 與 Store play 是同一原當前玩家、棋局與手數且具期限與交易的候選。兩者之外，sync、leave、messages POST、assessRooms 可先寫其應有裁定，無法替代行棋本身；同步還可能使仍有資格者返回。Store addMove、OnlineRoom.play 各少資格或提交。 | 各時間列首選隔離 Store play 後 savedGame 及 members。原 HTTP 案例保留身分、端點、拒絕／保存與 UI 結果。 |
| US2 離房：B 有資格且對手在線資格正常、B 有資格但對手先到期、B 已到期、均到期 | HTTP leave→服務 leave 與 Store leave 保留離房者會籍、期限裁決及釋位。若對手先到期，B 在線時應先得逾時勝利；B 仍暫離但有資格時認輸會讓對手獲勝。同步可能使 B 返回並取得不同終局；落子、訊息、排程可先裁決，均不釋位。OnlineRoom.resign／finish 無身份與提交。 | Store leave 首讀棋局和有效成員，保留 HTTP 認輸與逾時案例。先讀證明已提交認輸，避免下一次裁定掩蓋初始錯誤。 |
| US2 同步：期限前原席返回、到期席讀取、另一仍具資格席返回、兩人到期 | HTTP sync→服務 sync 與 Store sync 是全部已知能用原身分續期並提交的候選。另一頁的同步會更新它自己的最後在線時間，且可能代作裁定；排程、行棋、離房、聊天可另裁但無法續期。OnlineRoom.checkIn／evaluate 只有領域結果。 | 隔離 Store sync 首讀原席時間與棋局；使用另一原席的在期限內同步建立前置。在 HTTP 看原席返回、會籍權限、重啟；F3 看原分頁。 |
| US2 定時評估先到與逾期返回 | plan.md 的定時評估與 Store assessRooms 都能寫入逾期結果；前者由排程引發，後者可以明確安排為唯一交易。同步、落子、離房、訊息可另裁，但有各自的發起者及效果。 | 固定順序，先讀到期同步的提交，再在第二門檻只執行一次 Store assessRooms，首讀已作廢；實際排程接線仍待驗。 |
| US3 訊息送出遭拒或獲准時的期限與順序 | 合約僅有 HTTP POST 能發訊息；研究沒有公開聊天服務或 Store 宣告。GET 只能讀訊息，沒有時間副作用；Store play、leave、sync、assessRooms 都可能先裁同一結果，沒有發訊息的權限和效果。領域 evaluate 無訊息與持久交易。 | 保留原 HTTP；先讀 savedGame 與 members，再 GET；對順序和空白拒絕的首 GET 能見實際訊息。期限歸因受排程限制，見風險。 |
| US3 重整、重啟與房內外隔離 | 原分頁同步可讀回聊天，也會更新在線；GET 是獨立且無副作用的訊息觀測。其他成員的 POST 能再寫訊息；同一重送能掩蓋漏提交，重啟首讀之前不重送。 | 原成員 GET 作首讀、房外 GET 證明拒絕；再同步驗原席及棋局，保留雙頁與第三房外頁。 |

在可能遭修復的情境，先比對「回應正確但已多存一手」「拒絕正確但仍保留錯誤的會員時間」「回應拒絕但裁定交給下一次同步」「頁面回退後被一份新同步修復」四類最小反例。用上表的首讀分別保護棋步、會員時間、隔離操作的裁定及舊盤畫面。若在 HTTP 啟動排程的環境中無法辨識實際寫入者，以獨立 Store 案例或明列未涵蓋處理。

## 測試資料與環境

### 環境

- **資料庫**：以 Testcontainers 隔離 MySQL 8.4 的 `connect_four_test`，套用專案遷移。每例及每組參數重建空資料庫或清除所有測試房、席位、收據、棋局、棋步、在線與訊息；重啟案例本身保留同一資料庫。依 research.md §3–4。
- **獨立資料存取**：用遷移後的資料庫及獨立連線，直接建立有 `Connections` 公開建構入口的 `OnlineRoomStore`；在專用資料庫上、HTTP 與定時處理服務均未啟動時建立資料與執行命令。若以 HTTP 啟動套用遷移，必須先完整關閉應用與排程，再建立本案例資料。以另一連線首次讀取已完成命令的提交。依 research.md §3 及其參考測試環境、Store 宣告和唯讀摘錄。
- **HTTP**：用隔離測試服務，不接瀏覽器的測試只發出案例指定請求。保留原 Bearer 認證、HTTP、交易與真資料庫。原啟動環境可能啟用排程，其先後限制見風險。依 research.md §2–4。
- **時間**：確定性案例的 T 固定為 `2026-12-13T00:00:00Z`，按指定值前進至微秒。API 及斷線雙頁使用業務 Clock；隔離 Store 用相同時間值或 Clock 參數。一般雙頁在 T 進行。頁面同步的 2 秒用單調經過時間，兩個前景頁均連線且不加延遲，不以固定業務鐘量畫面時間。
- **先手**：除雙分支先手案例外，開局配置由小明迋牌。先手案例各指定一次小明、小華。採用 research.md §4 的可控先手來源。
- **識別值**：HTTP 憑證由三個獨立分頁事前產生且彼此不同；直接 Store 使用對應的 HA、HB，也就是同一憑證的雜湊。R、G、C、A、B 在 HTTP 為當次建房、入房及開局回應的房間 ID、棋局 ID、房碼、小明 ID、小華 ID。Store 直接建資料時 R、G、A、B 為本例提供且不同的 UUID，房碼 K7M4PX。U1～U99 為測試輸入的 UUID，固定採 `00000000-0000-4000-8000-` 後接 12 位十進位補零編號，如 U5 對應 `00000000-0000-4000-8000-000000000005`。重送保持相同憑證、目標和輸入。Store 的「對應請求摘要」使用相同操作及內容的正式標準化值。
- **雙頁**：前後端隔離埠 5194、8194；小明、小華、小美各用獨立瀏覽器情境，重新整理保留原頁身分。按鈕用 UI 已規劃文字或對應欄定位。晚到回應案例固定新舊回應的交付順序；斷線案例只隔離指定頁。依 research.md §2、§4 與 ui/plan.md §3–5。
- **棋序**：欄從 1 到 7，輪流送每一手實際 hand 編號；第 n 手用 U(n+4)，只用正在行棋的席位。橫四 `1,7,2,7,3,7,4`，直四 `1,2,1,2,1,2,1`，斜升 `1,2,2,3,7,3,3,4,7,4,6,4,4`，斜降 `7,6,6,5,1,5,5,4,1,4,2,4,4`。滿盤無連四 `5,4,3,2,3,3,4,4,6,7,4,2,2,4,5,3,2,2,7,2,7,1,4,5,3,3,1,1,1,1,5,7,7,5,1,6,7,5,6,6,6,6`；滿盤有連四 `5,5,5,6,3,7,1,4,4,5,1,4,7,2,5,6,3,3,7,7,5,2,1,2,2,1,1,7,6,2,4,1,4,4,3,6,7,6,6,2,3,3`。
- **期限資料**：一手棋使 B 為第 2 手當前玩家，固定 B 發起同一操作；用不同已確認在線時間取得「B 先到期」與「A 先到期」，避免用錯輪者驗期限。起始兩席最後在線為 T。建立較晚的在線時間時，僅用該席原憑證在指定時間同步一次，並在命令前首讀 members 確認，不以觀測同步修復結果。到 T+30s 送指定操作：同時到期（A=T、B=T）、B 先到期且 A 在線（A=T+26s、B=T）、B 先到期且 A 仍離線（A=T+4s、B=T）、A 先到期且 B 在線（A=T、B=T+26s）、A 先到期且 B 仍離線（A=T、B=T+4s）。短暫離線用 A=T+26s、B=T，於 T+29.999999s 由 B 同步。讀取本身不改在線；30 秒恰到即到期。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席 | 小明 A、房間 R、房碼 K7M4PX | 環境「獨立資料存取」；用 R、K7M4PX、A、小明、HA、U1、摘要、T 呼叫 `OnlineRoomStore.registerRoom`。 | US1 DB-01 之後 |
| Store 雙席 | 小明 A、小華 B，最後在線皆為 T | Store 單席，再以 R、B、小華、YELLOW、HB、T 呼叫 `OnlineRoomStore.addMember`。 | US1 DB-02 之後 |
| Store 一手棋 | G、小明先手，第 1 手第 1 欄，輪到小華 | Store 雙席，再以 R、G、A、T 呼叫 `OnlineRoomStore.createGame`，以 G、1、1 呼叫 `OnlineRoomStore.addMove`。 | US1 DB-03 之後 |
| HTTP 單席 | 小明的 R、C、A | 小明向 `POST /api/online/rooms` 送 `{"operationId":"U1","nickname":"小明"}`。 | US1 BE-01 之後 |
| HTTP 雙席 | 原房 R 中的 A、B，皆未準備 | HTTP 單席，小華向 `POST /api/online/rooms/join` 送 `{"operationId":"U2","code":"C","nickname":"小華"}`。 | US1 BE-02 之後 |
| 小明已準備 | HTTP 雙席，只小明已準備 | HTTP 雙席，小明向 `POST /api/online/rooms/{roomId}/ready` 送 `{"operationId":"U3"}`。 | US1 BE-05 之後 |
| HTTP 空盤 | 原房 R 的空棋局 G，小明先手 | 小明已準備，小華向 `POST /api/online/rooms/{roomId}/ready` 送 `{"operationId":"U4"}`。 | US1 BE-06 之後 |
| HTTP 一手棋 | G，底列第 1 欄小明棋，小華走第 2 手 | HTTP 空盤，小明向 `POST /api/online/rooms/{roomId}/moves` 送 `{"operationId":"U5","gameId":"G","turnNumber":1,"columnNumber":1}`。 | US1 BE-09 之後 |
| HTTP 滿欄第 3 欄 | 第 3 欄有 6 顆交替的棋，小明走第 7 手 | HTTP 空盤，在 T 由小明、小華依序交替以 U5～U10 向 `POST /api/online/rooms/{roomId}/moves` 送手數 1～6，欄均為 3。 | US1 BE-09 之後 |
| HTTP 直四終局 | 小明 7 手直連四，原棋局 G | HTTP 空盤，依環境「棋序」中的直四向 `POST /api/online/rooms/{roomId}/moves` 送出 U5～U11。 | US1 BE-16 之後 |
| 瀏覽器雙席空盤 | 小明、小華在獨立頁面、原房 0 手 | 兩頁選「線上雙人」。小明用暱稱小明按「建立房間」，小華以暱稱小華及建立頁房碼按「加入房間」，兩人各按「準備」。 | US1 FE-01 之後 |
| 瀏覽器一手棋 | 同房、手數 1、輪到小華 | 瀏覽器雙席空盤，小明按第 1 欄、小華讀到確認結果。 | US1 FE-01 之後 |
| HTTP 兩則訊息 | 第 1 手棋局，順序為小明「你好」、小華「換你了」 | HTTP 一手棋，在 T 依序向 `POST /api/online/rooms/{roomId}/messages` 以 U81 與 U82 送兩則，待第一則確認才送第二則。 | US3 BE-36之後 |
| HTTP 終局且兩則訊息 | 小明已直四、原兩則按序保存 | HTTP 空盤時依序原身分送 U81 小明「你好」、U82 小華「換你了」到 `POST /api/online/rooms/{roomId}/messages`；依直四棋序交替走七手。 | US3 BE-36之後 |

驗算：欄序連四案例在最後一手前無任一方向連四。滿盤無連四案例 42 格填滿仍無勝方；滿盤有連四案例第 42 手讓小華以頂列第 1～4 欄成橫連四。時間差以每席最後在線時間獨立計算，例如 A=T+4s 時，T+30s 只過 26 秒，A 到 T+34s 才過期。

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

- 欄位等於某值或寫為 `欄位=值` 表示精確比對該欄，未寫的欄位不設斷言。null 為空值。代號依環境「識別值」替換成當房真值，會員以 ID 和暱稱辨認。
- 「恰好」以列出的項目為全集合。訊息、棋步、棋盤及標為「依序」的資料同時比對內容與順序；席位和競爭回應未寫順序時不比發生先後。棋盤為 6×7，由頂列到底列，座標列號自底列 1 起算；同值含已約定維持的落點、席色、棋步及結果。
- 「保持／仍為／不變」逐欄與輸入前指定觀測比對。首讀為目標操作返回後、可能補寫的另一業務操作之前的第一個獨立讀。HTTP 有活動排程時，首讀可比對已提交狀態，寫入者需要獨立證據。
- 「顯示」或「看見」比對畫面可見的文字或棋盤；「不含」以回應 JSON 有無對應資料和頁面有無相同文字判斷。「停用」表示使用者無法從該控制送出落子。
- 「2 秒內」為同一單調時基的兩個時間戳差 ≤ 2,000 毫秒。計時在成功回應確認起算，在對手頁兩個可見條件都滿足時停止。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FE-01 驗證。

#### DB-01 已建房席位可從獨立連線讀回

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止建房回傳成功但原席位未提交。
- **前置條件**：環境「獨立資料存取」「時間」「識別值」
- **輸入**：以測試輸入的 R、K7M4PX、A、「小明」、HA、U1、對應請求摘要、T 呼叫 `OnlineRoomStore.registerRoom`。
- **觀測通道**：回傳的 Admission；命令返回後從另一連線呼叫 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：Admission 房間 ID 等於 R、會員 ID 等於 A。讀回恰好一員，為 ID A、暱稱小明、未準備的席位，最後在線時間等於 T。
- **必須不變**：無，輸入前沒有可比較的同類結果。
- **預期 Red**：Admission 回傳 A，但另一連線讀回 0 名成員。
- **需求依據**：FR-001、FR-015

#### DB-02 公開資料存取可增加另一個席位

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.addMember`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止補入第二席後失去第一席。
- **前置條件**：Fixture「Store 單席」
- **輸入**：以 R、B、「小華」、YELLOW、HB、T 呼叫 `OnlineRoomStore.addMember`。
- **觀測通道**：返回值；命令返回後從另一連線呼叫 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：返回 true；讀回恰好為 A 小明及 B 小華，小華席色為 YELLOW、最後在線時間為 T。
- **必須不變**：小明的 ID、席色及在線時間保持原值。
- **預期 Red**：返回 true，但只讀到小華。
- **需求依據**：FR-001、FR-015

#### DB-03 已提交棋步按回合讀回

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.moves(gameId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止確認落子在新連線遺失。
- **前置條件**：Fixture「Store 雙席」
- **輸入**：以 R、G、A、T 呼叫 `OnlineRoomStore.createGame`，以 G、1、2 呼叫 `OnlineRoomStore.addMove`。
- **觀測通道**：命令返回後從另一連線呼叫 `OnlineRoomStore.moves(gameId)` 和 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：棋局為 G，先手為 A，結果為 `in_progress`，勝方為空；棋步依序恰好為 (1,2)。
- **必須不變**：無，棋局和棋步由本案例建立。
- **預期 Red**：寫入回傳成功，另一連線的棋步清單為空。
- **需求依據**：FR-015

#### BE-01 建房回傳可邀請的房碼

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建立者取得的房間沒有可分享的房碼。
- **前置條件**：環境「HTTP」「時間」「識別值」
- **輸入**：小明以原憑證送出 `POST /api/online/rooms`，資料為 `{"operationId":"U1","nickname":"小明"}`。
- **觀測通道**：HTTP 回應。
- **預期輸出**：201；`room.code` 為非空字串；`room.youMemberId` 等於唯一成員的 ID，該成員暱稱為小明、未準備，`room.status=waiting`。
- **必須不變**：無，輸入前沒有可比較的同類結果。
- **預期 Red**：201，`room.code` 為空。
- **需求依據**：FR-001

#### BE-02 加入分配另一個席位

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止加入者取代房主。
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/join`，資料為 `{"operationId":"U2","code":"C","nickname":"小華"}`。
- **觀測通道**：HTTP 回應。
- **預期輸出**：201；`room.id=R`、`room.code=C`；成員恰好為小明和小華，席色不同，`room.youMemberId` 等於小華的 ID。
- **必須不變**：小明的成員 ID、暱稱與席色與建房回應相同。
- **預期 Red**：201，成員只有小華。
- **需求依據**：FR-001、US1-1

#### BE-03 同一准入重送保留原席位

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止重送加入後取得不同席位。
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小華將同一筆 `{"operationId":"U2","code":"C","nickname":"小華"}` 送往 `POST /api/online/rooms/join` 兩次，並等待兩份回應。每輪重建房間，分別依序重送與同時送出。
- **觀測通道**：兩份 HTTP 回應；全部返回後首讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：兩份均為 201，原收據相同；成員恰好為小明和同一個 ID 的小華。
- **必須不變**：小明的 ID 與席色不變。
- **預期 Red**：重送回 409，或讀回的成員 ID 與首份收據不同。
- **需求依據**：FR-016

#### BE-04 兩名訪客競爭最後席位

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止最後一席被分配兩次。
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小華和小美各以自己的憑證同時向 `POST /api/online/rooms/join` 送 `{"operationId":"U2","code":"C","nickname":"小華"}` 與 `{"operationId":"U3","code":"C","nickname":"小美"}`。
- **觀測通道**：兩份 HTTP 回應；其後首讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：恰好一份 201、一份 409 `ROOM_FULL`；成員為小明及 201 收據代表的唯一新成員。
- **必須不變**：小明的 ID 和席色不變。
- **預期 Red**：兩份均為 201。
- **需求依據**：FR-002、FR-016

#### BE-05 先準備的一方不會單獨開局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止一席準備便建立棋局。
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小明以原憑證送出 `POST /api/online/rooms/{roomId}/ready`，資料為 `{"operationId":"U3"}`。
- **觀測通道**：HTTP 回應；返回後首讀 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：200；房間仍為 `waiting`，小明已準備，`room.game=null`，讀回空的棋局結果。
- **必須不變**：小華仍未準備，雙方席位與會員 ID 不變。
- **預期 Red**：`room.game` 已有棋局。
- **需求依據**：FR-003

#### BE-06 第二席準備確認一局空盤

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止兩席準備完成卻沒有共同的空棋局。
- **前置條件**：Fixture「小明已準備」
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/ready`，資料為 `{"operationId":"U4"}`。在獨立房分別以先手來源選小明、小華。
- **觀測通道**：HTTP 回應；返回後首讀 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：200；`room.status=playing`、兩席已準備，棋盤為 42 個 null，`moveCount=0`、`turnNumber=1`，先手及當前玩家均為配置的原會員；保存的棋局 ID 與回應一致。
- **必須不變**：兩席 ID 與席色不變。
- **預期 Red**：`room.game` 的先手與配置不同。
- **需求依據**：FR-003、US1-3

#### BE-07 重複準備只保留原棋局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止重複準備建立第二局。
- **前置條件**：Fixture「小明已準備」
- **輸入**：小華將 `{"operationId":"U4"}` 向 `POST /api/online/rooms/{roomId}/ready` 同時送兩次；全返回後再送 `{"operationId":"U5"}`。
- **觀測通道**：HTTP 回應與 `OnlineRoomStore.savedGame(roomId)`，在 U5 前後各讀一次。
- **預期輸出**：U4 兩份均為 200 且收據相同；兩次讀取的同房棋局 ID 相同並等於 U4 的棋局 ID、棋步仍空。
- **必須不變**：U5 前的原先手與棋局 ID 維持。
- **預期 Red**：U5 後讀回另一個棋局 ID。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-08 同步只向原成員回房間

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外訪客讀到私有房間快照。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明以原憑證送出 `POST /api/online/rooms/{roomId}/sync`，無請求內容；用小美自己的憑證送同一房間的同步。
- **觀測通道**：兩份 HTTP 回應。
- **預期輸出**：小明 200 且原房 ID 和自身會員 ID 一致；小美 403 `ROOM_FORBIDDEN`，整份回應無房間快照。
- **必須不變**：小明快照的棋盤仍為空。
- **預期 Red**：小美 200 且有房內成員及棋盤。
- **需求依據**：FR-016

#### BE-09 落子落到最低的空格

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止棋子不遵循重力。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明以原憑證送出 `POST /api/online/rooms/{roomId}/moves`，資料為 `{"operationId":"U5","gameId":"G","turnNumber":1,"columnNumber":1}`。
- **觀測通道**：HTTP 回應；其後首讀 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：200；`room.game.lastMove` 為第 1 手、第 1 欄、底列第 1 格、小明席色；棋盤僅該格有棋，保存棋步恰好為 (1,1)。
- **必須不變**：棋局 ID、先手與結果 `in_progress` 不變。
- **預期 Red**：第 1 顆棋出現在底列上方。
- **需求依據**：FR-005

#### BE-10 同一手同時送兩次只換手一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止同一落子被提交兩次。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明將第 1 手第 1 欄同一請求平行送出兩次，兩份資料均為 `{"operationId":"U5","gameId":"G","turnNumber":1,"columnNumber":1}`。
- **觀測通道**：兩份 HTTP 回應；兩份返回後首讀 `OnlineRoomStore.savedGame(roomId)`，期間沒有同步或其他命令。
- **預期輸出**：兩份 200，`receipt.move` 相同且為第 1 手、第 1 欄、第 1 列、小明席色；盤面恰好一棋，`moveCount=1`、`turnNumber=2`，當前玩家為小華；保存棋步恰好為 (1,1)。
- **必須不變**：棋局 ID、先手與結果不變。
- **預期 Red**：快照看似一手，但保存棋步多於一筆。
- **需求依據**：FR-004、FR-005、FR-016、SC-003

#### BE-11 相同操作識別不可改欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止重用操作識別時改寫原落點。
- **前置條件**：Fixture「HTTP 一手棋」
- **輸入**：小明以原憑證送出 `POST /api/online/rooms/{roomId}/moves`，資料為 `{"operationId":"U5","gameId":"G","turnNumber":1,"columnNumber":2}`。
- **觀測通道**：HTTP 回應；其後首讀 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：409 `OPERATION_CONFLICT`。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 讀回的棋局 ID、先手、棋步、結果及勝方與輸入前相同。
- **預期 Red**：回傳 OPERATION_CONFLICT，但保存首手從第 1 欄變成第 2 欄。
- **需求依據**：FR-016

#### BE-12 非輪到玩家的落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止非輪到玩家的落子改寫已確認棋局。
- **前置條件**：Fixture「HTTP 一手棋」
- **輸入**：小明以原憑證送出 `POST /api/online/rooms/{roomId}/moves`，資料為 `{"operationId":"U80","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：HTTP 回應；其後首讀 `OnlineRoomStore.savedGame(roomId)`，首讀前無其他操作。
- **預期輸出**：409 `WRONG_TURN`。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 讀回的棋局 ID、先手、棋步、結果及勝方與輸入前相同。
- **預期 Red**：錯誤回應表面正確，但讀回的棋局新增第 2 手。
- **需求依據**：FR-005、US1-5

#### BE-13 舊手數的落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止舊手數的落子改寫已確認棋局。
- **前置條件**：Fixture「HTTP 一手棋」
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/moves`，資料為 `{"operationId":"U80","gameId":"G","turnNumber":1,"columnNumber":2}`。
- **觀測通道**：HTTP 回應；其後首讀 `OnlineRoomStore.savedGame(roomId)`，首讀前無其他操作。
- **預期輸出**：409 `STALE_TURN`。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 讀回的棋局 ID、先手、棋步、結果及勝方與輸入前相同。
- **預期 Red**：錯誤回應表面正確，但讀回的棋局覆蓋第 1 手。
- **需求依據**：FR-005、US1-5

#### BE-14 滿欄的落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止滿欄的落子改寫已確認棋局。
- **前置條件**：Fixture「HTTP 滿欄第 3 欄」
- **輸入**：小明以原憑證送出 `POST /api/online/rooms/{roomId}/moves`，資料為 `{"operationId":"U80","gameId":"G","turnNumber":7,"columnNumber":3}`。
- **觀測通道**：HTTP 回應；其後首讀 `OnlineRoomStore.savedGame(roomId)`，首讀前無其他操作。
- **預期輸出**：409 `COLUMN_FULL`。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 讀回的棋局 ID、先手、棋步、結果及勝方與輸入前相同。
- **預期 Red**：錯誤回應表面正確，但讀回的棋局第 3 欄出現第 7 顆棋。
- **需求依據**：FR-005、US1-5

#### BE-15 越界欄的落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止越界欄的落子改寫已確認棋局。
- **前置條件**：Fixture「HTTP 一手棋」
- **輸入**：小華向 `POST /api/online/rooms/{roomId}/moves` 以原憑證送 `{"operationId":"U80","gameId":"G","turnNumber":2,"columnNumber":0}`；另以同樣前提重建棋局測第 8 欄。。
- **觀測通道**：HTTP 回應；其後首讀 `OnlineRoomStore.savedGame(roomId)`，首讀前無其他操作。
- **預期輸出**：400 `INVALID_COLUMN`。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 讀回的棋局 ID、先手、棋步、結果及勝方與輸入前相同。
- **預期 Red**：錯誤回應表面正確，但讀回的棋局棋步增加。
- **需求依據**：FR-005、US1-5

#### BE-16 橫直與兩個斜向的連四均判勝

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止某一方向的第四顆連線漏判勝利。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：各開一局；用正規交替方式送「棋序」中的橫、直、斜升、斜降，並確認最後一手。
- **觀測通道**：最後一手前後的 HTTP 回應；最後一手返回後首讀 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：最後一手前各為 `in_progress`；最後一手 200、`room.status=finished`、`result=connect_four`、勝方為小明且下一手欄位為 null；保存結果和勝方一致。
- **必須不變**：最後一手前已確認的各棋步位置與席色不變。
- **預期 Red**：斜降最後一手後仍為 `in_progress`。
- **需求依據**：FR-006、US1-6

#### BE-17 無連四的滿盤才算和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止第 42 格填滿但無連四時漏判和局。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：交替送「棋序」的滿盤無連四 42 手。
- **觀測通道**：第 41、42 手 HTTP 回應與第 42 手提交後首讀的 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：第 41 手為 `in_progress`；第 42 手 200，`moveCount=42`、`result=draw`、勝方及下一手欄位皆為 null；保存結果為 `draw`。
- **必須不變**：已確認的前 41 手棋步不變。
- **預期 Red**：滿盤仍為 `in_progress`。
- **需求依據**：FR-006、US1-6

#### BE-18 滿盤最後一顆連四仍判勝

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止滿盤條件覆蓋最後一手連四。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：交替送「棋序」的滿盤有連四 42 手。
- **觀測通道**：第 41、42 手 HTTP 回應與第 42 手後首讀的 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：第 41 手為 `in_progress`；第 42 手 200，`moveCount=42`、`result=connect_four`，勝方為小華；保存結果與勝方一致。
- **必須不變**：已確認的前 41 手棋步不變。
- **預期 Red**：`result=draw` 但頂列小華已橫連四。
- **需求依據**：FR-006、US1-6

#### BE-19 終局後新手遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止直四終局後仍增加棋步。
- **前置條件**：Fixture「HTTP 直四終局」
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/moves`，資料為 `{"operationId":"U80","gameId":"G","turnNumber":8,"columnNumber":2}`。
- **觀測通道**：HTTP 回應；其後首讀 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：409 `GAME_FINISHED`。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 讀回的棋局 ID、先手、棋步、結果及勝方與輸入前相同。
- **預期 Red**：回 409，但保存棋步增加到 8 手。
- **需求依據**：FR-005、FR-016、US1-5

#### BE-20 同一終局手重送回原裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止終局手重送導致重裁。
- **前置條件**：Fixture「HTTP 直四終局」
- **輸入**：小明以原憑證送出 `POST /api/online/rooms/{roomId}/moves`，資料為 `{"operationId":"U11","gameId":"G","turnNumber":7,"columnNumber":1}`。
- **觀測通道**：HTTP 回應；其後首讀 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：200；收據的棋步、結果、勝方與第 7 手原收據相同。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 讀回的棋局 ID、先手、棋步、結果及勝方與輸入前相同。
- **預期 Red**：回 200 但勝方變成小華。
- **需求依據**：FR-016

#### BE-21 等候離房釋位並清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止補位沿用離房前的準備狀態。
- **前置條件**：Fixture「小明已準備」
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/leave`，資料為 `{"operationId":"U4"}`，返回後立即讀成員；再由小美送 `{"operationId":"U5","code":"C","nickname":"小美"}` 到 `POST /api/online/rooms/join`。
- **觀測通道**：第一次離房回應、補位前 `OnlineRoomStore.members(roomId)`、加入回應。
- **預期輸出**：離房 200；首讀成員恰好是未準備的小明；補位 201，小美取得原空席，雙方未準備且無棋局。
- **必須不變**：小明的會員 ID、席色及房碼不變。
- **預期 Red**：補位前仍讀到小明 `ready=true`。
- **需求依據**：FR-007、US1-7

#### BE-22 最後一席離開後舊房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止空房被舊房碼重新打開。
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小明以原憑證送出 `POST /api/online/rooms/{roomId}/leave`，資料為 `{"operationId":"U2"}`；再由小華送 `{"operationId":"U3","code":"C","nickname":"小華"}` 到 `POST /api/online/rooms/join`。
- **觀測通道**：離房和加入的 HTTP 回應；補位嘗試前後 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：離房 200，補位前無席位，加入為 404 `ROOM_NOT_FOUND`，其後仍無席位。
- **必須不變**：無，輸入前沒有可比較的同類結果。
- **預期 Red**：加入回 201，舊房多出小華的席位。
- **需求依據**：FR-002、FR-007、US1-7

#### BE-23 等候離房重送不移除後來者

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止原離房重送移走已補位的成員。
- **前置條件**：Fixture「小明已準備」
- **輸入**：小華以 U4 離開後確認回應；小美以 U5、暱稱小美、房碼 C 加入；小華重送同一 U4 離房。
- **觀測通道**：兩份離房回應；補位完成及重送返回後各讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：重送 200，原收據相同且 `room=null`。
- **必須不變**：兩次成員讀值均為同 ID 的小明與小美，兩人未準備。
- **預期 Red**：回了原收據，但小美席位在重送後消失。
- **需求依據**：FR-016

#### FE-01 兩個獨立頁面從建房打到七手直四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單、準備與棋盤
- **意圖**：防止雙頁無法在同一房打完共同棋局。
- **前置條件**：環境「雙頁」；開啟兩個全新頁面。
- **輸入**：
  1. 兩頁選「線上雙人」。小明用「暱稱」小明按「建立房間」，小華用「暱稱」小華與小明頁面讀到的房碼按「加入房間」。
  2. 小明按「準備」，再由小華按「準備」。
  3. 小明按第 1 欄。記錄這手確認成功與小華頁同步完成的時點。
  4. 小華按第 2 欄、小明按第 1 欄，各確認後再開始下一手，續依第 2、1、2、1 欄完成共七手。
- **觀測通道**：兩頁的房碼、席位、棋盤、手數、回合與結果；第 3 步以同一計時來源記錄小明頁收到成功落子回應與小華可見棋子、新回合的時間。每一步在下一個操作前先觀測。
- **預期輸出**：
  1. 兩頁顯示相同房碼及小明、小華各自席位。
  2. 兩頁在同一局顯示 42 格空盤、0 手與小明先手。
  3. 兩頁都有底列第 1 欄的一顆小明棋，手數為 1；小華頁顯示「輪到你了」，小明頁顯示「等待對手落子」且停用各欄；以成功確認起算，小華在 2 秒內看到棋子與新回合。
  4. 兩頁同為 7 手，第 1 欄底部連續 4 顆小明棋、第 2 欄底部 3 顆小華棋，皆顯示「小明獲勝」且停用各欄。
- **必須不變**：每步已確認的先前棋子位置及顏色不變。
- **預期 Red**：小華在第 7 手後看到 6 手並仍可選欄。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-6

#### FE-02 加入表單說明房滿或失效

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止加入失敗時畫面未說明原因。
- **前置條件**：環境「雙頁」；分別在獨立房按 FE-01 的建房、加入步驟建立已滿的等候房；另房由小明單獨建房後按「離開房間」關閉，保留兩次回應房碼。
- **輸入**：小美在「暱稱」輸入小美，「房碼」分別輸入兩席等候房與最後一席離開後保留的房碼，各按「加入房間」。
- **觀測通道**：小美的表單和房間畫面。
- **預期輸出**：滿房顯示「房間已滿」，關房顯示「找不到房間，或房碼已失效」；均留在入房表單。
- **必須不變**：輸入前的小美沒有該房席位，錯誤後保持無席。
- **預期 Red**：關房嘗試停在表單但沒有理由。
- **需求依據**：FR-002、US1-2

#### FE-03 晚到同步不回退棋盤

- **類型**：TDD Slice
- **介面／seam**：F2、B3／棋盤與同步回應
- **意圖**：防止較低版本覆蓋較新盤面。
- **前置條件**：Fixture「瀏覽器雙席空盤」
- **輸入**：扣留小華在 0 手時已回傳的同步回應；小明按第 1 欄；讓小華先收到 1 手的較高 revision。阻止其後同步交付，送達扣留的 0 手回應。
- **觀測通道**：小華兩份同步回應的房間 ID 與 revision，以及舊回應交付並呈現後第一個畫面。
- **預期輸出**：已收到同房較低 revision；畫面保留 1 手、底列第 1 欄的小明棋、小華回合及有空位的欄控制。
- **必須不變**：較高版本畫面的棋盤、手數及回合不變。
- **預期 Red**：畫面在交付舊回應後呈現空盤 0 手。
- **需求依據**：FR-004、US1-4

#### FE-04 原有兩種選單模式可走棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單與同機或人機棋盤
- **意圖**：防止線上入口阻斷既有單機玩法。
- **前置條件**：環境「雙頁」
- **輸入**：從首頁進「同機雙人」，按第 1 欄再按第 2 欄；回到模式選單進「人機對戰」，按第 1 欄並觀察電腦確認一手。
- **觀測通道**：兩種模式可見的棋盤、席位及回合。
- **預期輸出**：同機前兩手依紅黃輪替且由底列落下；人機顯示玩家與電腦席位，玩家後由電腦走一手，已確認後回玩家操作，電腦走棋期間停用玩家輸入。
- **必須不變**：各模式已落棋不因下一手消失。
- **預期 Red**：同機點第 2 欄仍放紅棋，或人機沒有電腦席。
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤採用指定配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上等候與棋盤
- **意圖**：防止線上桌遊主題套用錯誤。
- **前置條件**：Fixture「瀏覽器雙席空盤」
- **輸入**：小明按第 1 欄，小華按第 2 欄，各自等確認。
- **觀測通道**：兩頁背景與棋子渲染樣式、文字字族及席色文字。
- **預期輸出**：深藍背景色為 #0B1630；紅、黃實棋為 #F76472、#FFD15C；採 `system-ui, -apple-system, BlinkMacSystemFont, sans-serif` 字族序列；棋色有文字可以辨識。
- **必須不變**：無，實棋在本案例輸入中生成。
- **預期 Red**：已落棋子呈現黑白或頁面字族缺少指定的 sans-serif。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-06 驗證。

#### DB-04 隔離同步寫入未到期的原席位

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止 30 秒前原身分已可同步卻未提交新的在線時間。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 短暫離線。
- **輸入**：小華以 HB 呼叫 `OnlineRoomStore.sync(R, HB, T+29.999999s 的 Clock)`。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。
- **預期輸出**：成功回到會員 B；首讀 B 的最後在線時間為 T+29.999999s，棋局仍為 `in_progress`。
- **必須不變**：A 的在線時間仍為 T+26s。`OnlineRoomStore.savedGame(roomId)` 讀回的棋局 ID、先手、棋步、結果及勝方與輸入前相同。
- **預期 Red**：回傳會員 B，但首讀的在線時間仍為 T。
- **需求依據**：FR-010

#### DB-05 隔離定時評估提交雙到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止背景評估完畢但作廢尚未提交。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 同時到期。
- **輸入**：以 T+30s 的 Clock 呼叫 `OnlineRoomStore.assessRooms` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。
- **預期輸出**：首讀結果為 `void`、無勝方。
- **必須不變**：雙席最後在線時間均為 T。`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。
- **預期 Red**：評估返回，獨立首讀仍為 `in_progress`。
- **需求依據**：FR-010

#### DB-06 隔離落子：B 先到期、A 在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止落子在「B 先到期、A 在線」漏做應有的期限處理。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 B 先到期、A 在線。
- **輸入**：原席位 B 呼叫 `OnlineRoomStore.play(R, HB, U80, 對應請求摘要, G, 2, 2, T+30s)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。
- **預期輸出**：首讀結果為 `timeout`、勝方為 A。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 有效成員的在線時間維持前置值。
- **預期 Red**：命令完成後首讀仍為 `in_progress`，後續同步或排程才可能補裁定。
- **需求依據**：FR-010、US2-4

#### DB-07 隔離落子：A 先到期、B 在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止落子在「A 先到期、B 在線」漏做應有的期限處理。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 A 先到期、B 在線。
- **輸入**：原席位 B 呼叫 `OnlineRoomStore.play(R, HB, U80, 對應請求摘要, G, 2, 2, T+30s)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。
- **預期輸出**：首讀結果為 `timeout`、勝方為 B。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 有效成員的在線時間維持前置值。
- **預期 Red**：命令完成後首讀仍為 `in_progress`，後續同步或排程才可能補裁定。
- **需求依據**：FR-010、US2-4

#### DB-08 隔離落子：B 先到期、A 仍離線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止落子在「B 先到期、A 仍離線」漏做應有的期限處理。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 B 先到期、A 仍離線。
- **輸入**：原席位 B 呼叫 `OnlineRoomStore.play(R, HB, U80, 對應請求摘要, G, 2, 2, T+30s)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。
- **預期輸出**：首讀結果為 `in_progress`、無勝方。時限規則仍待另一席同步返回或到期。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 有效成員的在線時間維持前置值。 有效會籍仍為 A 與 B。
- **預期 Red**：首讀 B 的最後在線時間成為 T+30s，已到期的 B 被視為返回。
- **需求依據**：FR-010、US2-4

#### DB-09 隔離落子：A 先到期、B 仍離線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止落子在「A 先到期、B 仍離線」漏做應有的期限處理。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 A 先到期、B 仍離線。
- **輸入**：原席位 B 呼叫 `OnlineRoomStore.play(R, HB, U80, 對應請求摘要, G, 2, 2, T+30s)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。
- **預期輸出**：首讀結果為 `in_progress`、無勝方。時限規則仍待另一席同步返回或到期。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 有效成員的在線時間維持前置值。 有效會籍仍為 A 與 B。
- **預期 Red**：首讀已出現勝方，另一席尚未返回或到期。
- **需求依據**：FR-010、US2-4

#### DB-10 隔離落子：同時到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止落子在「同時到期」漏做應有的期限處理。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 同時到期。
- **輸入**：原席位 B 呼叫 `OnlineRoomStore.play(R, HB, U80, 對應請求摘要, G, 2, 2, T+30s)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。
- **預期輸出**：首讀結果為 `void`、無勝方。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 有效成員的在線時間維持前置值。
- **預期 Red**：命令完成後首讀仍為 `in_progress`，後續定時評估才可能補作廢。
- **需求依據**：FR-010、US2-4

#### DB-11 隔離離房：B 先到期、A 在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止離房在「B 先到期、A 在線」漏做應有的期限處理。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 B 先到期、A 在線。
- **輸入**：原席位 B 呼叫 `OnlineRoomStore.leave(R, HB, U80, 對應請求摘要, T+30s 的 Clock)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。若呼叫的正式結果回報離席，核對下一個讀取中的有效席位。
- **預期輸出**：首讀結果為 `timeout`、勝方為 A。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 有效成員的在線時間維持前置值。 B 保留原有效席位供讀取裁定。
- **預期 Red**：首讀仍為 `in_progress` 或被改成 `resignation`。
- **需求依據**：FR-010、US2-4

#### DB-12 隔離離房：A 先到期、B 在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止離房在「A 先到期、B 在線」漏做應有的期限處理。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 A 先到期、B 在線。
- **輸入**：原席位 B 呼叫 `OnlineRoomStore.leave(R, HB, U80, 對應請求摘要, T+30s 的 Clock)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。若呼叫的正式結果回報離席，核對下一個讀取中的有效席位。
- **預期輸出**：首讀結果為 `timeout`、勝方為 B。 有效成員僅剩 A。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 有效成員的在線時間維持前置值。
- **預期 Red**：首讀仍為 `in_progress` 或被改成 `resignation`。
- **需求依據**：FR-010、US2-4

#### DB-13 隔離離房：B 先到期、A 仍離線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止離房在「B 先到期、A 仍離線」漏做應有的期限處理。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 B 先到期、A 仍離線。
- **輸入**：原席位 B 呼叫 `OnlineRoomStore.leave(R, HB, U80, 對應請求摘要, T+30s 的 Clock)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。若呼叫的正式結果回報離席，核對下一個讀取中的有效席位。
- **預期輸出**：首讀結果為 `in_progress`、無勝方。時限規則仍待另一席同步返回或到期。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 有效成員的在線時間維持前置值。 有效會籍仍為 A 與 B。 B 保留原有效席位供讀取裁定。
- **預期 Red**：首讀 B 的最後在線時間成為 T+30s，已到期的 B 被視為返回。
- **需求依據**：FR-010、US2-4

#### DB-14 隔離離房：同時到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止離房在「同時到期」漏做應有的期限處理。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 同時到期。
- **輸入**：原席位 B 呼叫 `OnlineRoomStore.leave(R, HB, U80, 對應請求摘要, T+30s 的 Clock)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。若呼叫的正式結果回報離席，核對下一個讀取中的有效席位。
- **預期輸出**：首讀結果為 `void`、無勝方。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 有效成員的在線時間維持前置值。 B 保留原有效席位供讀取裁定。
- **預期 Red**：命令完成後首讀仍為 `in_progress`，後續定時評估才可能補作廢。
- **需求依據**：FR-010、US2-4

#### DB-15 隔離同步：B 先到期、A 在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止同步在「B 先到期、A 在線」漏做應有的期限處理。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 B 先到期、A 在線。；以環境同一時鐘取樣。
- **輸入**：原席位 B 呼叫 `OnlineRoomStore.sync(R, HB, T+30s 的 Clock)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。
- **預期輸出**：首讀結果為 `timeout`、勝方為 A。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 有效成員的在線時間維持前置值。
- **預期 Red**：命令完成後首讀仍為 `in_progress`，後續同步或排程才可能補裁定。
- **需求依據**：FR-010、US2-4

#### DB-16 隔離同步：A 先到期、B 在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止同步在「A 先到期、B 在線」漏做應有的期限處理。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 A 先到期、B 在線。；以環境同一時鐘取樣。
- **輸入**：原席位 B 呼叫 `OnlineRoomStore.sync(R, HB, T+30s 的 Clock)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。
- **預期輸出**：首讀結果為 `timeout`、勝方為 B。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 
- **預期 Red**：命令完成後首讀仍為 `in_progress`，後續同步或排程才可能補裁定。
- **需求依據**：FR-010、US2-4

#### DB-17 隔離同步：B 先到期、A 仍離線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止同步在「B 先到期、A 仍離線」漏做應有的期限處理。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 B 先到期、A 仍離線。；以環境同一時鐘取樣。
- **輸入**：原席位 B 呼叫 `OnlineRoomStore.sync(R, HB, T+30s 的 Clock)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。
- **預期輸出**：首讀結果為 `in_progress`、無勝方。同步回傳的房間為 `paused` 且仍是原席位。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 有效成員的在線時間維持前置值。 有效會籍仍為 A 與 B。
- **預期 Red**：首讀 B 的最後在線時間成為 T+30s，已到期的 B 被視為返回。
- **需求依據**：FR-010、US2-4

#### DB-18 隔離同步：A 先到期、B 仍離線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止同步在「A 先到期、B 仍離線」漏做應有的期限處理。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 A 先到期、B 仍離線。；以環境同一時鐘取樣。
- **輸入**：原席位 B 呼叫 `OnlineRoomStore.sync(R, HB, T+30s 的 Clock)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。
- **預期輸出**：首讀結果為 `timeout`、勝方為 B。 首讀 B 最後在線時間為 T+30s。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 A 的最後在線時間維持 T。
- **預期 Red**：命令完成後首讀仍為 `in_progress`，後續同步或排程才可能補裁定。
- **需求依據**：FR-010、US2-4

#### DB-19 隔離同步：同時到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止同步在「同時到期」漏做應有的期限處理。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 同時到期。；以環境同一時鐘取樣。
- **輸入**：原席位 B 呼叫 `OnlineRoomStore.sync(R, HB, T+30s 的 Clock)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。
- **預期輸出**：首讀結果為 `void`、無勝方。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 有效成員的在線時間維持前置值。
- **預期 Red**：命令完成後首讀仍為 `in_progress`，後續定時評估才可能補作廢。
- **需求依據**：FR-010、US2-4

#### DB-20 待回席位離房時保存認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止仍有資格但暫離的原成員無法認輸。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 A 先到期、B 仍離線。
- **輸入**：小華以 HB 及 U80 呼叫 `OnlineRoomStore.leave(R, HB, U80, 對應請求摘要, T+30s 的 Clock)` 一次。
- **觀測通道**：命令返回後立即從獨立連線首讀 `OnlineRoomStore.savedGame(roomId)` 與 `OnlineRoomStore.members(roomId)`。即使命令拒絕也先讀，期間不做同步、重試或定時評估。
- **預期輸出**：首讀結果為 `resignation`、勝方 A；有效成員為 A。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 A 在線時間仍為 T。
- **預期 Red**：錯將離開當同步，保存結果為 `timeout`、勝方 B。
- **需求依據**：FR-008、FR-010

#### DB-21 持久化逾期返回不占用新的期限

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止較早到期的人藉同步延後雙到期作廢。
- **前置條件**：Fixture「Store 一手棋」；依環境「獨立資料存取」，從完成前置到首讀均無 HTTP、排程或其他房間寫入者；依「期限資料」以原會員準備 B 先到期、A 仍離線。
- **輸入**：B 在 T+30s 同步一次。先從獨立連線讀完，再在 T+34s 單獨呼叫 `OnlineRoomStore.assessRooms`。
- **觀測通道**：每個操作返回後即用 `OnlineRoomStore.members(roomId)` 及 `OnlineRoomStore.savedGame(roomId)` 讀取；第二次評估前無其他寫入。
- **預期輸出**：首讀 B 在線時間仍為 T、結果為 `in_progress`；T+34s 第二次首讀結果為 `void`、無勝方。
- **必須不變**：A 在線時間維持 T+4s。`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。
- **預期 Red**：T+30s 的 B 被續期，以致 T+34s 未作廢。
- **需求依據**：FR-010、US2-4

#### BE-24 有資格玩家主動離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止進行中的主動離房不保存對手勝利。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。
- **輸入**：小明以原憑證送出 `POST /api/online/rooms/{roomId}/leave`，資料為 `{"operationId":"U80"}`。以 T 進行中與另一獨立房 T+5s 雙方暫離但仍有期限各做一次。
- **觀測通道**：HTTP 回應；返回後立即從另一連線首讀 `OnlineRoomStore.savedGame(roomId)`，不先同步。
- **預期輸出**：200；保存結果為 `resignation`、勝方小華；離房後回應無房間快照。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。
- **預期 Red**：回 200，但保存結果仍為 `in_progress`。
- **需求依據**：FR-008、US2-1

#### BE-25 5 秒界線開始暫停

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 5 秒整仍視離線對手在線。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。 依「期限資料」保持 B 最後在線為 T。
- **輸入**：在獨立房分別將時鐘推至 T+4.999999s、T+5s、T+5.000001s，僅 A 同步一次。
- **觀測通道**：A 的 HTTP 快照與首讀 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：門檻前 B 為 `online`、房間為 `playing`；門檻當下及之後 B 為 `away`、房間為 `paused`。
- **必須不變**：已確認的棋局 ID、棋步及 `in_progress` 結果不變。
- **預期 Red**：T+5s 仍為 `playing`。
- **需求依據**：FR-009、US2-2

#### BE-26 暫停時原當前玩家落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止仍在線且輪到的玩家在對手暫離時落子。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。；先由 B 於 T+4s 同步，使 B 在線、A 最後在線為 T。
- **輸入**：於 T+5s、T+5.000001s 的獨立房各送一次：小華以原憑證送出 `POST /api/online/rooms/{roomId}/moves`，資料為 `{"operationId":"U80","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：HTTP 回應與返回後首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；沒有後續同步。
- **預期輸出**：409 `GAME_PAUSED`。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 讀回的棋局 ID、先手、棋步、結果及勝方與輸入前相同。 B 在線時間仍為 T+4s。
- **預期 Red**：收到 GAME_PAUSED 但新增第 2 手，或 B 的在線時間被落子刷新。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-27 允許落子仍不重設在線時間

- **類型**：TDD Slice
- **介面／seam**：B2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止合法落子被當成在線確認。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。
- **輸入**：時鐘推至 T+4s。小華以原憑證送出 `POST /api/online/rooms/{roomId}/moves`，資料為 `{"operationId":"U80","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：HTTP 回應與其後首讀 `OnlineRoomStore.members(roomId)`；無同步。
- **預期輸出**：200 且確認第 2 手。
- **必須不變**：小華最後在線時間仍為 T。
- **預期 Red**：200，首讀小華時間為 T+4s。
- **需求依據**：FR-005、FR-010

#### BE-28 重啟保留最後確認的棋局和回合

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止服務重啟後未到期者收到錯誤棋局。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。；T+26s 僅 A 同步；停止服務，保留資料庫，在 T+29.999999s 啟動服務。
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/sync`，無請求內容。
- **觀測通道**：HTTP 回應與其後首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。
- **預期輸出**：200；原房 R、原 B 席、G、第 1 欄底列仍是小明棋、手數 1、下一手 2 且輪到小華、結果為 `in_progress`；兩席在線，房間 `playing`。
- **必須不變**：保存的棋步、棋局 ID、先手、結果和 A 的在線時間不變。
- **預期 Red**：B 回來但取得新棋局或空盤。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-29 服務重啟不延長原截止時間

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止重啟為原席位另起 30 秒。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。；T+26s 僅 A 同步；停止服務，在同資料庫上於 T+30s 啟動。
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/sync`，無請求內容。
- **觀測通道**：HTTP 回應與其後首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。
- **預期輸出**：200，原 B 的 `canAct=false`，結果為 `timeout`、勝方 A。
- **必須不變**：B 的在線時間仍為 T；原棋步不變。
- **預期 Red**：原 B 的 `canAct=true` 且時間成為 T+30s。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-30 持房碼不能接管離線席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止持有邀請碼的房外人取得原席位。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。；小華離線，尚未到期。
- **輸入**：小美持房碼 C 以 `{"operationId":"U80","code":"C","nickname":"小美"}` 嘗試加入。
- **觀測通道**：HTTP 回應；返回後首讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：409 且 code 為 `ROOM_UNAVAILABLE` 或 `ROOM_FULL` 中與合約適用條件相符的拒絕；無房間快照或原席位憑證。
- **必須不變**：原成員依舊只有 A、B，原 ID 和席色保持。
- **預期 Red**：第三人收 201 並接到 B 的席位。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-31 重送認輸不能重裁

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止同一認輸在重疊請求或重送時再次寫入不同終局。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。
- **輸入**：A 將 `{"operationId":"U80"}` 同時送往 `POST /api/online/rooms/{roomId}/leave` 兩次；兩次回應後從獨立連線首讀，再用相同憑證和 U80 重送。
- **觀測通道**：三份 HTTP 回應；重送前後各一次 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：三份皆為 200、原收據一致、`room=null`；首次讀取為 `resignation`、勝方 B。
- **必須不變**：重送前已保存的勝方、結果、棋局及棋步不變。
- **預期 Red**：第二份 200 的收據或保存勝方與第一份不同。
- **需求依據**：FR-008、FR-016

#### BE-32 同房命令只能由原身分送出

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／原身分授權
- **意圖**：防止房外憑證借用已知房間資料送出有效房內命令。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。
- **輸入**：於 T 使用小美獨立憑證，在各自重建且已符合操作狀態的房送準備（雙席等候）、落子（G、手 2、欄 2）及離房；每筆 `operationId=U80`。
- **觀測通道**：HTTP 回應；各命令後首讀 `OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：均為 403 `ROOM_FORBIDDEN`；送準備時仍雙方未準備且無棋局。
- **必須不變**：已存在的成員、準備、在線時間、棋步及結果不變。
- **預期 Red**：房外離房成功並將棋局裁決。
- **需求依據**：FR-016

#### BE-33 期限生效時的 HTTP 落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／行棋、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止 落子 的 HTTP 路徑在截止時間回應時仍呈現錯誤的期限結果。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。；重建房間分別用「期限資料」安排下列情境。若比較不同角色，B 仍是原成員且是第 2 手當前玩家。首讀前不使用任何其他 HTTP 請求。
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/moves`，資料為 `{"operationId":"U80","gameId":"G","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：HTTP 回應；其返回後第一次從獨立連線讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。HTTP 啟動的排程仍可能搶先寫入，見「風險與未涵蓋」。
- **預期輸出**：每列以獨立房執行。B 先到期、A 在線 → `timeout`，勝方 A；A 先到期、B 在線 → `timeout`，勝方 B；B 先到期、A 仍離線 → `in_progress`，勝方 無；同時到期 → `void`，勝方 無；A 先到期、B 仍離線 → `in_progress`，勝方 無。 B 已到期時為 403 `RECONNECT_EXPIRED`；B 在線且 A 到期時，回 409 `GAME_FINISHED`；B 仍離線且 A 到期時，回 409 `GAME_PAUSED`。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 仍有效者的在線時間維持前置值。
- **預期 Red**：拒絕回應表面正確，但「B 先到期、A 在線」首讀仍是 `in_progress`。
- **需求依據**：FR-010、US2-4

#### BE-34 期限生效時的 HTTP 離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／同步或離房、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止 離房 的 HTTP 路徑在截止時間回應時仍呈現錯誤的期限結果。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。；重建房間分別用「期限資料」安排下列情境。若比較不同角色，B 仍是原成員且是第 2 手當前玩家。首讀前不使用任何其他 HTTP 請求。
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/leave`，資料為 `{"operationId":"U80"}`。
- **觀測通道**：HTTP 回應；其返回後第一次從獨立連線讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。HTTP 啟動的排程仍可能搶先寫入，見「風險與未涵蓋」。
- **預期輸出**：每列以獨立房執行。B 先到期、A 在線 → `timeout`，勝方 A；A 先到期、B 在線 → `timeout`，勝方 B；B 先到期、A 仍離線 → `in_progress`，勝方 無；同時到期 → `void`，勝方 無；A 先到期、B 仍離線 → `resignation`，勝方 A。 B 已到期時為 403 `RECONNECT_EXPIRED`；B 在線且 A 已到期時，200 且離房未改寫 B 的逾時勝利；B 仍暫離但有資格時，200 且離房判認輸。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 仍有效者的在線時間維持前置值。
- **預期 Red**：拒絕回應表面正確，但「B 先到期、A 在線」首讀仍是 `in_progress`。
- **需求依據**：FR-010、US2-4

#### BE-35 期限生效時的 HTTP 同步

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／同步或離房、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止 同步 的 HTTP 路徑在截止時間回應時仍呈現錯誤的期限結果。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。；重建房間分別用「期限資料」安排下列情境。若比較不同角色，B 仍是原成員且是第 2 手當前玩家。首讀前不使用任何其他 HTTP 請求。
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/sync`，無請求內容。
- **觀測通道**：HTTP 回應；其返回後第一次從獨立連線讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`。HTTP 啟動的排程仍可能搶先寫入，見「風險與未涵蓋」。
- **預期輸出**：每列以獨立房執行。B 先到期、A 在線 → `timeout`，勝方 A；A 先到期、B 在線 → `timeout`，勝方 B；B 先到期、A 仍離線 → `in_progress`，勝方 無；同時到期 → `void`，勝方 無；A 先到期、B 仍離線 → `timeout`，勝方 B。 200，快照的結果與保存狀態相同；B 到期時 `canAct=false`。等待列快照為 `paused`。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 B 到期列的在線時間仍為 T。
- **預期 Red**：拒絕回應表面正確，但「B 先到期、A 在線」首讀仍是 `in_progress`。
- **需求依據**：FR-010、US2-4

#### FE-06 隔離分頁後續局或看到已裁定的結果

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B3／斷線、重整、原房棋盤
- **意圖**：防止離線回來時遺失已確認盤面或顯示錯誤結局。
- **前置條件**：Fixture「瀏覽器雙席空盤」；同一雙頁旅程的續局及到期分支各用一個獨立房。保留兩個原頁憑證。
- **輸入**：
  1. 小明按第 1 欄。隔離小華頁網路，記錄其最後成功同步為 T；讓小明在 T+4s 同步，於 T+5s 再送同步。
  2. 續局房讓小明在 T+26s 完成一份同步；固定時鐘在 T+29.999999s，解除小華網路隔離並在原頁面重整。
  3. 到期房讓小明在 T+26s 完成一份同步；時鐘推至 T+30s，小明同步後，再解除小華網路隔離並以原頁重整。
- **觀測通道**：兩頁房碼、各自席位、盤面、手數、欄按鈕、輪到誰及結果文字，並核對同步回應的時點。
- **預期輸出**：
  1. 小明看到「等待重連」，盤面保留底列第 1 欄一顆小明棋、手數 1，欄控制停用。
  2. 小華回同一房同一原位，兩頁同為原盤 1 手，輪到小華且只有小華可落子。
  3. 兩頁仍為 1 手，見「小明獲勝。對手重連已逾時」並鎖盤。
- **必須不變**：原房碼、第 1 手位置、席色和手數跨斷線及返回維持。
- **預期 Red**：重整後小華得到空盤，或到期後仍可落子。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-07 確認離開後對手看到認輸勝利

- **類型**：TDD Slice
- **介面／seam**：F3／對局離開與結果
- **意圖**：防止認輸後對手畫面仍可操作。
- **前置條件**：Fixture「瀏覽器雙席空盤」
- **輸入**：小明按「離開房間」，看到「離開將判為認輸」後確認；由小華原頁同步。
- **觀測通道**：小華可見的終局文字與棋盤控制。
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，欄控制停用。
- **必須不變**：小華仍在原房，畫面仍為原空盤。
- **預期 Red**：小華繼續看到自己的回合且可選欄。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FE-08 驗證。

#### BE-36 雙方讀回相同訊息順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止已確認訊息在另一成員讀取時遺失或順序倒置。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。
- **輸入**：小明以原憑證送出 `POST /api/online/rooms/{roomId}/messages`，資料為 `{"operationId":"U81","messageText":"你好"}`；首筆確認後，小華以原憑證送出 `POST /api/online/rooms/{roomId}/messages`，資料為 `{"operationId":"U82","messageText":"換你了"}`；其後兩人各查詢訊息。
- **觀測通道**：兩份送出收據、兩個成員獨立 GET 及任何同步前的 `OnlineRoomStore.savedGame(roomId)`。
- **預期輸出**：兩個 POST 為 200；兩個 GET 皆恰好依序讀回 (1, A, 小明, 你好) 與 (2, B, 小華, 換你了)，與收據相同。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 讀回的棋局 ID、先手、棋步、結果及勝方與輸入前相同。
- **預期 Red**：小華讀到兩則，但順序是 2、1。
- **需求依據**：FR-012、FR-015、US3-1

#### BE-37 兩人同時聊天各占一個序號

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止並行合法訊息使用相同順序而遺失一則。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。
- **輸入**：各用原身分同時送出小明的 `{"operationId":"U81","messageText":"你好"}` 與小華的 `{"operationId":"U82","messageText":"換你了"}`。
- **觀測通道**：兩份 POST 完成後首個原成員 GET。
- **預期輸出**：兩份回應 200；清單恰好為兩則，序號依次為 1、2；每則的發送者、內容及序號等於各自收據。
- **必須不變**：無，訊息由本案例建立。
- **預期 Red**：兩份收據均聲稱為序號 1。
- **需求依據**：FR-012、FR-016

#### BE-38 重送聊天只保留一則

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止已確認的訊息因重送增加副本。
- **前置條件**：Fixture「HTTP 一手棋」；沒有瀏覽器或非指定請求；時鐘由環境控制。
- **輸入**：小明兩次送相同 `{"operationId":"U81","messageText":"你好"}`；各自重建房間驗證並行與已提交但未取得第一份回應後的重送。
- **觀測通道**：伺服器已返回的收據與兩份請求結束後首個原成員 GET。
- **預期輸出**：兩份 HTTP 狀態均為 200 且原收據相同，訊息清單恰好為 (1, A, 小明, 你好)。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 讀回的棋局 ID、先手、棋步、結果及勝方與輸入前相同。
- **預期 Red**：重送回了相同收據但清單新增第二則「你好」。
- **需求依據**：FR-012、FR-016

#### BE-39 字數界線以碼位計算

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止採用錯誤的訊息字數界線。
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：小華以 U83 送「😀」重複 1、99、100、101 次的純字串作為 `messageText`，每組各用原兩則的新房。
- **觀測通道**：POST 回應及小明第一次 GET。
- **預期輸出**：1、99、100 碼位各回 200，讀回第三則恰好為送出的原字串；101 碼位回 400 `MESSAGE_TOO_LONG`，仍恰好為原兩則。
- **必須不變**：原兩則的順序、序號、暱稱及內容不變。
- **預期 Red**：100 個 😀 卻回 MESSAGE_TOO_LONG。
- **需求依據**：FR-013、US3-2

#### BE-40 空白內容不入列

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白訊息進入清單。
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/messages`，資料為 `{"operationId":"U83","messageText":"  "}`。
- **觀測通道**：POST 回應及小明第一次 GET。
- **預期輸出**：400 `MESSAGE_BLANK`；清單恰好為原兩則。
- **必須不變**：原兩則內容及順序不變。
- **預期 Red**：回 400 但讀回第三則純空白訊息。
- **需求依據**：FR-013、US3-2

#### BE-41 房外人看不到訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止持房碼的房外人讀到私有聊天。
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：小美以原憑證送出 `GET /api/online/rooms/{roomId}/messages`，無請求內容。
- **觀測通道**：小美的 HTTP 回應與小明的 GET。
- **預期輸出**：小美 403 `ROOM_FORBIDDEN`，整份回應無房內訊息；小明恰好讀到原兩則。
- **必須不變**：原訊息清單及順序不變。
- **預期 Red**：小美回 403 但回應中仍有「換你了」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-42 房外人無法插入訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外人使用房間識別插入訊息。
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：小美以原憑證送出 `POST /api/online/rooms/{roomId}/messages`，資料為 `{"operationId":"U83","messageText":"房外文字"}`。
- **觀測通道**：POST 回應及小明第一次 GET。
- **預期輸出**：403 `ROOM_FORBIDDEN`；清單恰好為原兩則。
- **必須不變**：原兩則順序、暱稱、內容不變。
- **預期 Red**：回 403，但清單多出「房外文字」。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-43 發送和查詢不刷新在線時間

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止聊天被誤當成同步確認。
- **前置條件**：Fixture「HTTP 兩則訊息」；另在同樣前提各重建一房。
- **輸入**：T+4s 時小華分別在獨立房以 U83 送「收到」與 GET 查詢訊息。
- **觀測通道**：HTTP 回應；每個請求返回後首讀 `OnlineRoomStore.members(roomId)`，其前無同步。
- **預期輸出**：兩組 HTTP 均回 200；寫入取到「收到」的收據，讀取取到原兩則。
- **必須不變**：兩房小華的在線時間均仍為 T。
- **預期 Red**：成功 POST 後小華在線時間變為 T+4s，或 GET 本身使時間改變。
- **需求依據**：FR-010、FR-012

#### BE-44 終局後重啟讀回原局與聊天順序

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D4／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止服務重啟後同一房丟失先前確認的聊天。
- **前置條件**：Fixture「HTTP 終局且兩則訊息」
- **輸入**：保留同一資料庫和原憑證，在 T 重啟服務後，由小華先 GET 讀取，再同步原房。
- **觀測通道**：重啟後首次原成員 GET 及同步 HTTP 回應。
- **預期輸出**：GET 恰好依原序返回兩則並帶原發送者及內容；同步仍是原房 R、原席 B、原棋局 G、7 手及小明勝方。
- **必須不變**：原第 7 手棋盤、結果和訊息順序保持。
- **預期 Red**：同步回了正確終局，但 GET 只有第一則訊息。
- **需求依據**：FR-015、US3-1

#### BE-45 發訊息遭拒時仍判在線對手獲勝

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止期限處理被發訊息的拒絕分支略過。
- **前置條件**：Fixture「HTTP 兩則訊息」；依「期限資料」建立 B 先到期、A 在線。首讀前沒有任何非指定請求。
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/messages`，資料為 `{"operationId":"U83","messageText":"返回了"}`。
- **觀測通道**：HTTP 回應；返回後立即獨立首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；其後由 A 以 `GET /api/online/rooms/{roomId}/messages` 唯讀訊息。該 GET 不補裁定。
- **預期輸出**：403 `RECONNECT_EXPIRED`；保存結果為 `timeout`，勝方為 A；清單恰好為原兩則。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 B 在線時間仍為 T，原訊息順序及內容不變。
- **預期 Red**：回 403，但首讀棋局仍是 `in_progress`。
- **需求依據**：FR-010、FR-012、US2-4

#### BE-46 較早到期的發訊息者不能提早裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止期限處理被發訊息的拒絕分支略過。
- **前置條件**：Fixture「HTTP 兩則訊息」；依「期限資料」建立 B 先到期、A 仍離線。首讀前沒有任何非指定請求。
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/messages`，資料為 `{"operationId":"U83","messageText":"返回了"}`。
- **觀測通道**：HTTP 回應；返回後立即獨立首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；其後由 A 以 `GET /api/online/rooms/{roomId}/messages` 唯讀訊息。該 GET 不補裁定。
- **預期輸出**：403 `RECONNECT_EXPIRED`；保存結果為 `in_progress`，無勝方；清單恰好為原兩則。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 B 在線時間仍為 T，原訊息順序及內容不變。
- **預期 Red**：回 403 但 B 被續期或提早判勝。
- **需求依據**：FR-010、FR-012、US2-4

#### BE-47 雙方到期時拒絕訊息並作廢

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止期限處理被發訊息的拒絕分支略過。
- **前置條件**：Fixture「HTTP 兩則訊息」；依「期限資料」建立 同時到期。首讀前沒有任何非指定請求。
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/messages`，資料為 `{"operationId":"U83","messageText":"返回了"}`。
- **觀測通道**：HTTP 回應；返回後立即獨立首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；其後由 A 以 `GET /api/online/rooms/{roomId}/messages` 唯讀訊息。該 GET 不補裁定。
- **預期輸出**：403 `RECONNECT_EXPIRED`；保存結果為 `void`，無勝方；清單恰好為原兩則。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 B 在線時間仍為 T，原訊息順序及內容不變。
- **預期 Red**：回 403，但首讀棋局仍是 `in_progress`。
- **需求依據**：FR-010、FR-012、US2-4

#### BE-48 仍在線者發訊息不略過對手逾期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止合法發訊息分支跳過對已到期對手的裁定。
- **前置條件**：Fixture「HTTP 兩則訊息」；期限資料「A 先到期、B 在線」。首讀前沒有任何非指定請求。
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/messages`，資料為 `{"operationId":"U83","messageText":"收到"}`。
- **觀測通道**：HTTP 回應；返回後立即獨立首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；其後由 B 唯讀 GET。
- **預期輸出**：B 的房內訊息以 200 確認，房間為終局；保存結果為 `timeout`、勝方 B，清單恰好是原兩則後接 (3, B, 小華, 收到)。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 B 的最後在線時間仍為 T+26s。
- **預期 Red**：回 200 且已存新訊息，但首讀保存結果仍是 `in_progress`。
- **需求依據**：FR-010、FR-012、US2-4

#### BE-49 仍有期限的離線者聊天不算返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止暫離且仍有資格的成員靠聊天觸發逾時勝利。
- **前置條件**：Fixture「HTTP 兩則訊息」；期限資料「A 先到期、B 仍離線」。首讀前沒有任何非指定請求。
- **輸入**：小華以原憑證送出 `POST /api/online/rooms/{roomId}/messages`，資料為 `{"operationId":"U83","messageText":"我在看"}`。
- **觀測通道**：HTTP 回應；返回後立即獨立首讀 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；在後續任何同步前讀取。
- **預期輸出**：保存結果仍為 `in_progress`、無勝方，仍等待 B 真正同步返回或到期。
- **必須不變**：`OnlineRoomStore.savedGame(roomId)` 的棋局 ID、先手、棋步與輸入前相同。 B 的在線時間仍為 T+4s。
- **預期 Red**：首讀變成 `timeout`、B 勝，或 B 的最後在線時間成為 T+30s。
- **需求依據**：FR-010、US2-4

#### FE-08 房內原位重整保留訊息，房外頁看不到

- **類型**：Acceptance Journey
- **介面／seam**：F3、F4、B4／聊天與原分頁重整
- **意圖**：防止房內聊天未恢復或對房外頁可見。
- **前置條件**：Fixture「瀏覽器一手棋」；開第三個獨立頁面作小美。
- **輸入**：
  1. 小明在聊天室輸入「你好」並傳送；小華讀到後輸入「換你了」並傳送。
  2. 小華保留身分重整原分頁，在期限內返回。
  3. 小美以只有同一房碼的獨立頁面嘗試加入該對局；以小美自己的身分嘗試 `GET /api/online/rooms/{roomId}/messages`。
- **觀測通道**：房內兩頁的訊息清單、暱稱、盤面、手數與當前玩家；小華重整後的房碼和席位；小美頁和 GET 回應。
- **預期輸出**：
  1. 兩頁依序恰好顯示小明「你好」、小華「換你了」。
  2. 小華回到原房原席，兩頁同樣顯示原兩則順序、原第 1 手棋盤、1 手及小華回合。
  3. 小美無房內席位、403 `ROOM_FORBIDDEN`，畫面和回應均不含任一房內訊息。
- **必須不變**：已確認的第 1 手落點、手數和當前玩家在送訊及重整下都保持。
- **預期 Red**：重整後順序變反，或小美頁面出現「你好」。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-09 聊天標記以原樣文字呈現

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室
- **意圖**：防止標記字串被當成 HTML。
- **前置條件**：Fixture「瀏覽器一手棋」
- **輸入**：小明在聊天室輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：小華畫面的聊天清單文字及訊息內容節點。
- **預期輸出**：新訊息是小明的原字串 `<b>將軍</b>`；訊息正文只有文字，未產生 b 元素。
- **必須不變**：小華仍見 1 手且輪到小華。
- **預期 Red**：訊息只顯示被加粗的「將軍」，沒有原始括號標記。
- **需求依據**：FR-014、US3-3

#### FE-10 不合規訊息顯示理由並保留舊清單

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室
- **意圖**：防止聊天拒絕時沒有正確錯誤回饋。
- **前置條件**：Fixture「瀏覽器一手棋」；先由小明傳「你好」，小華確認已讀到。
- **輸入**：小華在各自重建的房輸入兩個空格或 101 個「好」，按傳送。
- **觀測通道**：小華的聊天輸入區、錯誤提示與兩頁訊息清單。
- **預期輸出**：純空白顯示「請輸入訊息」；101 字顯示「訊息最多 100 字」。
- **必須不變**：小華的各自草稿保留；兩頁清單皆仍只有小明「你好」。
- **預期 Red**：101 字時只有一般錯誤提示，未顯示上限。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 確認落子後 2 秒內對方見棋步與新回合 | Acceptance Journey 的可計時斷言 | FE-01 | 每次執行的單一手即可判定上限；規格未要求統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、DB-02、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-04、BE-22、FE-02 |
| FR-003 | US1 | BE-05、BE-06、BE-07、FE-01 |
| FR-004 | US1 | BE-10、FE-01、FE-03 |
| FR-005 | US1、US2 | BE-09、BE-10、BE-12、BE-13、BE-14、BE-15、BE-19、BE-27 |
| FR-006 | US1 | BE-16、BE-17、BE-18、FE-01 |
| FR-007 | US1 | BE-21、BE-22 |
| FR-008 | US2 | DB-20、BE-24、BE-31、FE-07 |
| FR-009 | US2 | BE-25、BE-26、FE-06 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、BE-26、BE-27、BE-28、BE-29、BE-33、BE-34、BE-35、FE-06、BE-43、BE-45、BE-46、BE-47、BE-48、BE-49 |
| FR-011 | US2、US3 | BE-28、BE-29、BE-30、FE-06、FE-08 |
| FR-012 | US3 | BE-36、BE-37、BE-38、BE-43、BE-45、BE-46、BE-47、BE-48、FE-08 |
| FR-013 | US3 | BE-39、BE-40、BE-41、BE-42、FE-08、FE-10 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-28、BE-29、FE-06、BE-36、BE-44、FE-08 |
| FR-016 | US1、US2、US3 | BE-03、BE-04、BE-07、BE-08、BE-10、BE-11、BE-19、BE-20、BE-23、BE-30、BE-31、BE-32、BE-37、BE-38、BE-41、BE-42 |
| FR-017 | US1 | FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-10 |
| SC-004 | US3 | FE-08 |
| SC-005 | US3 | BE-41、FE-08 |

- 後端獨立驗證同一操作重送、競爭最後席與拒絕後保存（FR-016、SC-003）。雙頁案例無法以畫面判斷交易提交者或實作同一請求的重送。FR-007 等候釋位及閉房由真 API 和公開資料存取驗證，瀏覽器只確認拒絕提示。
- NFR-001、SC-002、SC-001 需看兩頁結果；後端提供棋步及快照，無法量化瀏覽器畫面。FR-017、FR-018 和 FR-014 的純文字畫面由瀏覽器驗證，API 不呈現模式、顏色、字體或 HTML。
- 跨故事情境 1 由「終局後重啟讀回原局與聊天順序」及 US2 的原席恢復、US3 的原分頁聊天共同保護。跨故事情境 2 由准入競爭、準備／行棋／離開／聊天重送以及原身分授權的後端案例保護。

## 風險與未涵蓋

- **HTTP 期限寫入歸因**。正確的 HTTP 拒絕加正常的首次保存讀值，可能來自排程先寫。測試 Clock 只控制期限生效時點；參考 `startHttp` 啟用 online profile，排程有 1 秒 fixedDelay，沒有排程關閉或順序證據。保留 HTTP 的實際授權、傳輸、回應和保存觀測；對同角色、同資格和同時點的 play、leave、sync 用隔離 Store 的首讀識別命令漏裁。需查實服務是否接到同一交易，以及時間與排程的實際啟用。訊息沒有已證實等價的獨立寫入入口，HTTP B4 無法排除排程代裁，包括拒絕與合法發送兩分支。需有獨立排程控制或提交順序／寫入者證據才能證明發訊息自己在回應前提交裁定。依 [research.md §3–4](research.md)。
- **自身定時排程與事務故障**。隔離評估案例能驗交易結果。真排程的接線、同一到期瞬間 HTTP 與排程的確切相對順序，以及故障注入後回滾／重試，缺少可重現的控制或觀測入口。資料模型要求同交易保存收據與狀態；重送與競態案例驗證可見唯一結果。
- **重啟與臨界 UI**。雙頁驗 5 秒和 30 秒的指定時點，後端驗微秒界線與重啟。真網路延遲、高負載下的分布以及跨瀏覽器未規定。NFR-001 是本機單次可斷言的門檻，未另加百分位要求。
- **參考能力與最新欄位**。應用尚待實作；參考宣告的 snapshot 欄位部分落後，HTTP 斷取現行 OpenAPI。Store 呼叫中未列各錯誤映射，直接案例只斷言回傳所支援的資料及用公開唯讀方法讀回的效果。D4 缺少可確認的公開資料存取函式，由 B4 的已提交讀回及重啟覆蓋。
- **舊版與視覺範圍**。原電腦策略及其他選局分支缺少規格或可執行版本，FR-017 只斷言模式入口與可觀測輪替。視覺斷言使用已明訂色值、字族和文字識別。另待正式實作決定聊天傳送控制的可用定位，避免自行指定未定版按鈕文字。抽籤兩分支驗證選定先手，機率分布沒有需求門檻。
- **跨拒絕分支**。落子測試在唯一個拒絕條件成立時斷言合約代碼。期限案例使用合法格式與仍輪到的原席，先確認期限處理。未規定同時格式錯誤、換身分與逾期時的細項錯誤優先序。保留業務效果與合約明定的代碼，不把非必要回應格式當作產品行為。
