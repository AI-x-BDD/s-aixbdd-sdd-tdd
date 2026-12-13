# 技術研究與決策紀錄 (Research): 四子棋線上雙人對戰

**Feature Branch**: `006-connect-four-online-pvp`
**Date**: 2026-12-13
**Spec**: [spec.md](./spec.md)

## 1. 模式與部署邊界

- **Decision**: 延用 OpenJDK 25、Spring Boot 3.5.16、Maven 3.9、Vue 3、Vite 7 和 Node.js 26。新增獨立的線上房間服務與 `online` profile，沿用 `Game`、`Board`。線上開發埠為後端 8193、前端 5193，線上 E2E 為後端 8194、前端 5194。
- **Rationale**:
  - FR-001、FR-004～006、SC-001。線上服務以席位對應 `Participant`，讓棋局規則仍使用既有領域類別。同機開局、同機重開與機器人回手都是既有操作，仍經原本服務。啟用 `online` 時才建立線上資料來源與遷移。延用既有對局畫面與現有埠分隔。 [既有技術決策](../005-connect-four/research.md)
  - 本機確認 OpenJDK 25.0.4、Maven 3.9.11、Node.js 26.8.2、Docker 29.10.1。8193、5193、8194、5194、3308 當時無程序監聽。線上服務尚未部署。
- **Alternatives considered**:
  - **重用同機 GameService 的房間**：其公開路徑、重開行為和 30 分鐘閒置規則適用既有模式，直接延伸會把訪客權限與線上斷線判決帶入原有模式。

---

## 2. 玩家身分與雙頁同步

- **Decision**: 採 REST JSON，使用 `/api/online/rooms` 路徑。建房及入座分開。房碼由 `SecureRandom` 產生並受唯一約束。分頁在送出建房或加入前，用 Web Crypto 建立 32 個隨機位元組的 Bearer token，並用 `sessionStorage` 保存。後端只保存憑證的 SHA-256 雜湊。每 500 毫秒呼叫房間同步操作，網路往返時最多保留一個同步請求。依房間與版本套用回覆。
- **Rationale**:
  - FR-001～005、FR-011～014、FR-016、NFR-001；比對開房、加入、返回原房、同時落子、聊天及舊回覆晚到。房碼只定位房，對既有房內資料的存取以座位憑證判定。同步含在線報到，因此用 POST，回覆不快取。落子及其他操作成功時可立刻套用回覆，後續同步只套用較新版本。
  - 500 毫秒輪詢間隔低於 2 秒驗收門檻，剩餘時間用於請求與渲染。端到端延遲需實測。分頁儲存支援重新整理，驗收以各自開啟頁面為準。建房及加入可在收到回覆前重送相同憑證與操作識別值，且回應無須回傳憑證。聊天文字經 Vue 插值呈現。 [MDN sessionStorage](https://developer.mozilla.org/en-US/docs/Web/API/Window/sessionStorage) · [MDN 隨機值](https://developer.mozilla.org/en-US/docs/Web/API/Crypto/getRandomValues)
- **Alternatives considered**:
  - **WebSocket**：需要維護持久連線，仍需定義身分、重連與持久化。兩人房間的本機 2 秒門檻可先用現有 HTTP 工具驗證。
  - **把房碼當憑證**：第三人有房碼時可冒充原席位，違反 FR-011、FR-016。

---

## 3. 持久化與同時操作

- **Decision**: 採獨立 MySQL 8.4 InnoDB、Spring JDBC、MySQL Connector/J 和 Flyway。用 JDBC 交易以房間主鍵 `SELECT … FOR UPDATE` 鎖定房間，再驗證操作、保存變更與回覆版本。加入、準備、落子、離開和發訊息採呼叫方操作識別碼去重。落子另有 `(game_id, turn_number)` 唯一約束。由持久化的落子順序重建 `Game`。
- **Rationale**:
  - FR-002～008、FR-010～013、FR-015～016、SC-003～004；比對搶座、重複準備、重送落子、兩個不同操作識別碼競爭同一手、同時聊天、最後一手撞上退出或逾時、重啟後重送。先按操作識別碼讀取既有結果，同鍵異內容拒絕，重送同一個操作須得到同一個業務結果。最新畫面可再同步。落子重播至多 42 次。線上開局以同一房間交易控制，已有終局則不寫第二個結果。失敗交易不得留下半筆資料。
  - MySQL 的鎖定讀取對房間主鍵排序同房交易。Spring Boot 管理 JDBC、MySQL Connector/J 與 Flyway 相依版本。 [MySQL 鎖定讀取](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking-reads.html) · [Spring Boot 相依版本](https://docs.spring.io/spring-boot/3.5/appendix/dependency-versions/coordinates.html)
- **Alternatives considered**:
  - **程序記憶體鎖**：服務重新啟動後無法還原房間、重送結果和棋局。
  - **只鎖棋局版本**：加入與準備發生在棋局建立之前，聊天與終局也跨及房間狀態，必須為各路徑另外建立一致性條件。

---

## 4. 報到、斷線與重啟

- **Decision**: 使用可注入的 Java `Clock`，持久化兩席最後確認在線時間，採 5 秒暫離、30 秒重連。Spring 排程與房間操作走同一個斷線判定及交易。先以舊時間裁定，再更新報到。伺服器重啟依持久化時間和原期限繼續。
- **Rationale**:
  - FR-007～011、FR-015～016；比對正常輪詢、5 秒暫離、30 秒邊界、單方逾時、另一方仍在期限內、雙方逾時、主動退出、最後一手與重啟。排程使雙方皆離線時仍可作廢。進行中的操作也在房間鎖內裁定，排程延遲不能延長期限。重啟逾過期限的結果照同一規則裁定。
- **Alternatives considered**:
  - **只在接到下一個請求時判定**：兩人皆已離線時無法確定作廢。若重連先更新時間再判定，亦可能誤讓逾時者恢復棋局。

---

## 5. 測試與資料庫環境

- **Decision**: 後端採 JUnit 5、Spring Boot Test 的真 HTTP 服務、Testcontainers MySQL 與 JaCoCo。線上整合測試綁定 Maven `online-tests` profile。前端用 Node.js 內建測試執行器驗證狀態版本歸併，用 Playwright Chromium 的兩個隔離瀏覽器情境驗收。線上開發與 E2E 使用 Docker Compose 的獨立 MySQL 服務，開發埠 3308，E2E 埠 3309，各有獨立儲存。
- **Rationale**:
  - 涵蓋 FR-001～016、NFR-001、SC-001～005。JUnit 使用可控制時鐘及固定先手。真 MySQL 以兩個獨立 HTTP 請求重現搶座、重送、同一手競爭、退出與終局競爭。重啟測試用相同資料庫建立另一個服務實例。Playwright 驗證等待方控制是否停用，和線上呈現是否與後端一致。
  - 後端保留 `mvn -B test`，完整線上驗收用 `mvn -B -Ponline-tests clean verify`。前端規劃 `node --test test/*.test.js`、`npm run build`、`npx playwright test`（既有模式）及獨立 config 的 `npx playwright test --config playwright.online.config.js`。需要 Docker 的測試在完整驗收中禁止略過。 [Testcontainers MySQL](https://java.testcontainers.org/modules/databases/mysql/) · [Playwright 瀏覽器情境](https://playwright.dev/docs/browser-contexts) · [Node.js 測試執行器](https://nodejs.org/api/test.html)
- **Alternatives considered**:
  - **H2**：無法替 MySQL 證明相同的鎖定、唯一約束碰撞與遷移結果。
  - **只用模擬後端的 E2E**：無法驗證兩分頁真的共用房間、網路回覆與資料庫保存一致。
