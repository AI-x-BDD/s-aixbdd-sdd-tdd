# 四子棋

四子棋是由 Vue 前端和 Spring Boot 後端組成的網頁遊戲。玩家可以同機對戰、與機器人對弈，或用房碼邀請朋友線上對戰。同機與機器人對局存在記憶體。線上房間、棋局和聊天訊息存在 MySQL。

## 同機與機器人玩法

1. 在首頁選擇「雙人對戰」或「與機器人對戰」。雙人模式由玩家 A 先下，再與玩家 B 輪流下。機器人模式由你先下，機器人會自動回手。
2. 選擇一個尚未填滿的欄位。棋子會落到該欄最下方的空格。也可以用 Tab 移到欄位，再按 Enter 或空白鍵落子。
3. 先在橫向、直向或斜向連成四顆棋子的一方獲勝。棋盤填滿且雙方都沒有連四時，這局是和局。
4. 對局中可選擇「重新開始」。結束後可選擇「再玩一局」。兩者都會在目前模式開新局。要切換模式，請選擇「選擇模式」。

## 同機與機器人模式

安裝 JDK 25、Maven、Node.js 和 npm。本次使用 Maven 3.9.11、Node.js 26.8.2 和 npm 11.19.1 驗證。下列兩組指令都從 repo 根目錄開始，在不同終端機執行，並讓兩個程序保持執行。

終端機一啟動後端，使用 `127.0.0.1:8191`。

```sh
cd connect-four/backend
mvn -B spring-boot:run
```

終端機二安裝前端依賴並啟動 Vite。

```sh
cd connect-four/frontend
npm ci
npm run dev
```

開啟 [http://127.0.0.1:5191](http://127.0.0.1:5191) 開始遊戲。可在另一個終端機確認前端能連到後端。預期回應為 `{"status":"UP"}`。

```sh
curl --fail --silent --show-error http://127.0.0.1:5191/api/health
```

要停止服務，在兩個終端機各按 Ctrl+C。

## 線上雙人模式

先確認 Docker 已執行，且終端機能使用 `docker compose`。從 repo 根目錄開兩個終端機，分別啟動後端和前端。

1. 在第一個終端機啟動線上後端。後端會讀取專案的 [Compose 設定](compose.online.yml)，自動建立或啟動 `mysql-dev`。MySQL 通過健康檢查後，Flyway 會套用[資料表遷移](backend/src/main/resources/db/migration/)。首次啟動可能需要下載 MySQL 8.4 映像。

   ```sh
   cd connect-four/backend
   mvn -B spring-boot:run -Dspring-boot.run.profiles=online
   ```

2. 在第二個終端機啟動 Vite。首次使用或依賴異動時先執行 `npm ci`。

   ```sh
   cd connect-four/frontend
   npm ci
   npm run dev -- --mode online
   ```

3. 開啟兩個隔離的瀏覽器情境，例如一般視窗與無痕視窗。兩邊都開啟 [http://127.0.0.1:5193](http://127.0.0.1:5193)。一位玩家選擇「線上雙人」並開房。另一位用房碼加入。兩位都按「準備」後開始對局。

開局後依棋盤上方的回合提示輪流落子。等待對手時也能傳送 1 至 100 字的房內訊息。對戰中確認離開即認輸。對局結束後，回到模式選單即可另開新房。

- 建房或入房時若連線中斷，按「重試建立房間」或「重試加入房間」。按「稍後處理」會保留原操作，可在原分頁再次選擇線上雙人。
- 斷線滿 5 秒後暫停。從最後一次確認在線起算，在 30 秒內回到原分頁可恢復對局。單方逾時且對手在線時由對手獲勝。雙方都逾時則作廢。
- 如果訪客身分失效，確認「使用新身分」後需重新入座。若畫面提示已有房間紀錄且可返回，先按「返回原房間」。操作內容衝突時，可先更新房間狀態再決定是否重新送出。

Vite 將 `/api` 轉送到後端 8193。下列指令應回傳 `{"status":"UP"}`。

```sh
curl --fail --silent --show-error http://127.0.0.1:5193/api/health
```

### 資料存放與搬移

Git 保存 Compose 設定和建表腳本。在新電腦上啟動線上後端，Docker 會建立一套空白資料庫。房間、棋局和聊天紀錄保存在目前 Docker 主機的 `connect-four-online_mysql-dev` 資料卷，重啟後仍可讀取。若要搬移舊紀錄，需另外匯出及匯入 MySQL 資料。相同 Docker 主機上的多份專案副本預設共用這個資料卷。

自動啟動只適用於線上開發的預設資料庫。指定其他 `CONNECT_FOUR_DB_URL` 或 `SPRING_DATASOURCE_URL` 時，後端直接使用指定的資料庫。若自行管理預設位址的 MySQL，可在啟動前設定 `CONNECT_FOUR_MYSQL_AUTO_START=false`。

各環境使用獨立的 MySQL 8.4 資料庫。

| 用途 | MySQL 連接埠 | 資料庫 | 儲存 |
| --- | ---: | --- | --- |
| 線上開發 | 3308 | `connect_four_dev` | Compose `mysql-dev` volume |
| 雙頁 E2E | 3309 | `connect_four_e2e` | Compose `mysql-e2e` volume |
| 後端線上整合測試 | Testcontainers 動態配置 | `connect_four_test` | 每次測試啟動的容器 |

兩個 Compose 資料庫預設使用 `connect_four` 帳號。若要替首次初始化的資料庫指定密碼，請在啟動 MySQL 與對應的後端或 Playwright 前，設好相同的環境變數。開發用 `CONNECT_FOUR_DEV_DB_PASSWORD`，雙頁 E2E 用 `CONNECT_FOUR_E2E_DB_PASSWORD`。既有 volume 會保留原密碼。開發用後端也接受 `CONNECT_FOUR_DB_URL` 與 `CONNECT_FOUR_DB_USER`。

要停止線上開發服務，在兩個終端機各按 Ctrl+C，再回到 repo 根目錄停止 MySQL。這會保留開發資料。

```sh
docker compose -f connect-four/compose.online.yml --profile dev stop mysql-dev
```

## 完整測試與覆蓋率

從 repo 根目錄執行後端測試。第一個命令跑預設測試。第二個命令重跑預設測試，加跑真 HTTP 與 MySQL 整合測試，並產生 JaCoCo 報告。執行第二個命令前先啟動 Docker，Testcontainers 會自行啟動 MySQL。

```sh
cd connect-four/backend
mvn -B test
mvn -B -Ponline-tests clean verify
```

報告位於 [Surefire XML](backend/target/surefire-reports/)、[Failsafe XML](backend/target/failsafe-reports/) 與 [JaCoCo HTML](backend/target/site/jacoco/index.html)。

從 repo 根目錄執行前端建置、線上快照單元測試和原模式的 Playwright 回歸。Playwright 會在 5192 啟動 Vite，在 8192 啟動 Spring Boot。

```sh
cd connect-four/frontend
npm ci
npm run build
npx playwright install chromium
node --test test/*.test.js
npx playwright test
```

另從 repo 根目錄執行線上 Playwright 測試。測試會用 3309 的 MySQL，並在 5194 啟動 Vite、在 8194 啟動 Spring Boot。兩個隔離的瀏覽器情境共用同一個線上房間。NF-01 會輸出 10 手的同步時間。

```sh
docker compose -f connect-four/compose.online.yml --profile e2e up -d --wait mysql-e2e
cd connect-four/frontend
npx playwright test --config playwright.online.config.js
```

測試結束後，回到 repo 根目錄停止 E2E 的 MySQL。

```sh
docker compose -f connect-four/compose.online.yml --profile e2e stop mysql-e2e
```

## 測試結果

執行日期為 2026-12-13（臺灣時間）。線上開發用 MySQL 通過健康檢查，已套用三份 Flyway 遷移。兩種模式的首頁及健康檢查均成功。前端建置成功。後端完整驗證已包含預設測試，兩端合計 119 項通過。

| 命令 | 通過 | 失敗 | 錯誤 | 略過 |
| --- | ---: | ---: | ---: | ---: |
| 後端 `mvn -B test` | 31 | 0 | 0 | 0 |
| 後端 `mvn -B -Ponline-tests clean verify` | 86（31 個預設測試、55 個線上整合測試） | 0 | 0 | 0 |
| 前端 `node --test test/*.test.js` | 1 | 0 | 0 | 0 |
| 前端 `npx playwright test`（原模式） | 14 | 0 | 0 | 0 |
| 前端 `npx playwright test --config playwright.online.config.js` | 18 | 0 | 0 | 0 |

後端 JaCoCo 行覆蓋率為 **92.11%**（922／1001），分支覆蓋率為 **79.75%**（386／484）。

NF-01 的 10 手雙頁同步耗時依序為 709、710、708、206、706、707、706、706、708、709 毫秒，全部在 2 秒內。量測從送出者畫面確認落子起算，到對手畫面顯示相同落點與新回合為止。見 [線上模式測試計畫](../specs/006-connect-four-online-pvp/testplan.md#nf-01-落子與回合的雙頁同步時限)。
