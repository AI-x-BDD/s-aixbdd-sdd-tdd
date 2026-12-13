# 四子棋

四子棋是由 Vue 前端和 Spring Boot 後端組成的網頁遊戲。兩位玩家可以共用同一個瀏覽器，也可以由一位玩家和機器人對弈。後端把對局存在記憶體，重新啟動後端會清除對局。

## 玩法

1. 在首頁選擇「雙人對戰」或「與機器人對戰」。雙人模式由玩家 A 先下，再與玩家 B 輪流下。機器人模式由你先下，機器人會自動回手。
2. 選擇一個尚未填滿的欄位。棋子會落到該欄最下方的空格。也可以用 Tab 移到欄位，再按 Enter 或空白鍵落子。
3. 先在橫向、直向或斜向連成四顆棋子的一方獲勝。棋盤填滿且雙方都沒有連四時，這局是和局。
4. 對局中可選擇「重新開始」。結束後可選擇「再玩一局」。兩者都會在目前模式開新局。要切換模式，請選擇「選擇模式」。

## 本機啟動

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

## 完整測試與覆蓋率

從 repo 根目錄執行後端完整測試及 JaCoCo 覆蓋率。`clean verify` 會重跑完整測試並產生報告。

```sh
cd connect-four/backend
mvn -B test
mvn -B clean verify
```

報告位於 [Surefire XML](backend/target/surefire-reports/) 與 [JaCoCo HTML](backend/target/site/jacoco/index.html)。

從 repo 根目錄執行前端建置及完整 Playwright 測試。Playwright 會啟動自己的 Vite（5192）與 Spring Boot（8192），執行前請讓這兩個連接埠保持可用。

```sh
cd connect-four/frontend
npm ci
npm run build
npx playwright install chromium
npx playwright test
```

## 測試結果

執行日期為 2026-12-13（臺灣時間）。本機後端健康檢查、Vite 首頁及經 Vite 轉送的健康檢查均回傳 HTTP 200。前端建置成功。

| 命令 | 通過 | 失敗 | 錯誤 | 略過 |
| --- | ---: | ---: | ---: | ---: |
| 後端 `mvn -B test` | 29 | 0 | 0 | 0 |
| 後端 `mvn -B clean verify` | 29 | 0 | 0 | 0 |
| 前端 `npx playwright test` | 12 | 0 | 0 | 0 |

後端 JaCoCo 行覆蓋率為 **94.87%**（148／156），分支覆蓋率為 **94.29%**（66／70）。[測試計畫](../specs/005-connect-four/testplan.md)要求的 SETUP-01、SETUP-02、BE-01～22 和 FE-01～08 均已通過。詳細紀錄見 [Step 11 驗證](../docs/四子棋/goal-進度.md#step-11文件測試結果與本機提交)。
