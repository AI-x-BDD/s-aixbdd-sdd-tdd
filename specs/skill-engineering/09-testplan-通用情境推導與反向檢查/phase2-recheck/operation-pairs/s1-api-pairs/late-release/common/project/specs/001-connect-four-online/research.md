# 技術研究與決策紀錄 (Research): 四子棋線上雙人對戰

**Feature Branch**: `001-connect-four-online`
**Date**: 2026-12-14
**Spec**: [spec.md](./spec.md)

## 1. 應用結構與原規則

- **Decision**: 採用參考設定的 Java 25、Spring Boot 3.5.16、Maven 3.9、Vue 3、Vite 7、Node.js 26，在 `connect-four/backend` 與 `connect-four/frontend` 實作。用領域規則統一重力、輪替及勝負，保留同機雙人和人機模式入口。
- **Rationale**:
  - FR-005、FR-006、FR-017、FR-018、SC-001；版本核對自 [後端設定](../../reference/connect-four/backend/pom.xml) 與 [前端設定](../../reference/connect-four/frontend/package.json)。隔離根沒有可執行應用，智能對手的既有細節只以上述需求與提供宣告為依據。
  - 本機已核對 JDK、Maven 與 Node 主版本；待測以 `mvn -f connect-four/backend/pom.xml verify`、`npm --prefix connect-four/frontend run build` 驗證。Vite 官方 [Vite 7 遷移說明](https://v7.vite.dev/guide/migration) 提供執行環境版本門檻。
- **Alternatives considered**:
  - 合併成單一執行環境會偏離明確的 Java、Vue 分目錄要求。

---

## 2. 房間同步與授權

- **Decision**: 使用 REST JSON 及認證過的 POST 狀態同步，房內前景每秒一次。分頁預先產生座位憑證並保存在 sessionStorage；建立／加入與各受保護動作均以 Bearer 傳送，成功回傳房間與會員識別。前端以房間 revision 排除較舊回應，當前手數以伺服器為準。
- **Rationale**:
  - 涵蓋 FR-001～FR-007、FR-011～FR-016、NFR-001、SC-001～SC-005。參考 [服務宣告](../../reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlineRoomService.java.txt) 與 [資料存取宣告](../../reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)；HTTP 路由與欄位等待 API Planner 定義。
  - 同步含在線續期，是有狀態的 POST。用測試服務 8194、5194、獨立頁面與 Chromium 實測 2 秒門檻，開發埠為 8193、5193。
- **Alternatives considered**:
  - WebSocket 或 SSE 會增加額外連線協議與恢復處理。REST 已符合既有限制，同步門檻由測試證據確認。

---

## 3. 持久化、競態與重啟

- **Decision**: MySQL 8.4 InnoDB、Spring JDBC、Connector/J、Flyway；按房鎖定交易，將已確認的落子、訊息和操作收據一起提交。記錄最後在線時間，處理同步與定時檢查時統一判定，僅同步更新未到期的來訪者。30 秒過期的返回不續期；終局一旦確認即不覆蓋。
- **Rationale**:
  - FR-002、FR-003、FR-005、FR-007～FR-016、SC-003～SC-005；以 [MySQL 8.4 官方 locking read](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html) 支援房間列鎖。 [Spring Boot 3.5 官方設定](https://docs.spring.io/spring-boot/3.5/appendix/application-properties/) 提供資料源與 Flyway 設定。
  - 專案能力依 reference/connect-four/backend 的 Java 宣告、設定及讀取實作摘錄。OnlineRoomService 提供 create、join、ready、play、leave、sync，宣告使用 authorization。OnlineRoom 提供 play、resign、finish、snapshot、evaluate、checkIn、away、expired，建構參數為識別值、雙方資料及欄序列。OnlineRoomStore 的公開操作為 addMember、addMove、assessRooms、createGame、createRoom、joinRoom、leave、members、moves、play、ready、registerRoom、savedGame、sync。建構子 OnlineRoomStore(Connections) 接收 JDBC 連線來源，§4 的 OnlineTestEnvironment 可用 env::connect 提供。各命令的入參與回傳型別見參考宣告，成員相關命令含 tokenHash。宣告沒有提供完整應用接線，實際授權、交易與執行效果未查證。members(roomId) 查席位、暱稱、準備與最後在線時間，moves(gameId) 查手數與欄，savedGame(roomId) 查棋局、先手、棋步、結果及勝方。摘錄中的查詢均以 SELECT 讀取，savedGame 透過交易包裝提交或回滾，這些讀取路徑沒有業務資料更新。測試環境建構時啟動 MySQL 8.4 容器，startHttp() 建立 online context 並註冊業務時鐘與先手來源，advance(Duration) 更改該時鐘。[定時處理參考](../../reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java) 在 online 下宣告 fixedDelay=1000 毫秒，呼叫 rooms.assessRooms()。實際啟用狀態、各元件是否採用注入時鐘及排程控制能力未經執行驗證。棋局以既有順序重播合法棋步，結果以交易最後確認版本為準。
- **Alternatives considered**:
  - 單節點記憶體具備較少部署工序，但無法在服務重啟後提供持久復原。
  - 按端點獨立寫入易於拆分，無法維持落子與收據一起提交的約束。

---

## 4. 測試、工具與隔離

- **Decision**: 用 Docker Compose 提供開發 MySQL。測試用 JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4、JaCoCo、Node test runner 和 Playwright Chromium。時間邊界注入 Clock，先手分支注入可控抽籤來源。雙頁使用獨立 BrowserContext。
- **Rationale**:
  - FR-003～FR-006、FR-009～FR-011、FR-016、NFR-001、SC-001～SC-005；[測試環境參考](../../reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java) 確認同一容器跨 HTTP 重新啟動及註冊 Clock／首手的入口。參考 POM 含 JaCoCo 0.8.14 與 Failsafe。
  - 查證 [Playwright Context 隔離](https://playwright.dev/docs/browser-contexts)、[Testcontainers MySQL 模組](https://java.testcontainers.org/modules/databases/mysql/)、[JaCoCo 版本相容性](https://www.jacoco.org/jacoco/trunk/doc/changes.html)、[Node 26 測試執行器](https://nodejs.org/api/test.html)。待實作驗證：`docker compose -f connect-four/compose.yaml config --quiet`、`mvn -f connect-four/backend/pom.xml verify`、`npm --prefix connect-four/frontend test`、`npm --prefix connect-four/frontend run test:e2e`。Docker daemon 可查詢，容器、依賴及套件尚待初始化驗證。
- **Alternatives considered**:
  - H2 難以驗證 MySQL 的鎖及遷移；實際等待 30 秒難以精準再現邊界；測試正式埠及資料會干擾獨立開發。
