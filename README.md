# AI × TDD 實作｜從 1A2B 到四子棋

這是我在水球軟體學院《AI x BDD》道館四的作品。我先用 1A2B 建立開發流程，再用這套流程完成四子棋，最後從線上對戰的逾時錯誤改進測試計畫。

## 影片導覽

| YouTube 影片 | 片長 | 內容 |
| --- | --- | --- |
| [道館四實作｜AI 寫的測試全部通過，就能放心了嗎？](https://youtu.be/hGOc1H6A2a4) | 2:06 | 對手斷線滿 30 秒，系統拒絕落子，卻漏存勝負。看我如何改進 AI 的測試計畫，讓測試抓到這個錯誤。 |
| [四子棋遊戲展示｜換你落子！](https://youtu.be/4LtukX_-h0U) | 1:02 | 看人機對戰、同機雙人和線上對戰。最後用分割畫面展示兩位玩家的棋盤如何同步。 |

## 第一題｜從需求到可執行的測試

我把需求拆成使用者故事，再把每個測試案例交給 AI 依序寫測試、實作、重構。完整的 [Skill 套件](.agents/skills/)和 [Workflow 說明](docs/workflow/AI-x-TDD-Workflow說明.md)列出每一步的輸入、產出及確認時機。

1. `/s-specify` 撰寫需求，`/technical-research` 確認技術選擇。
2. `/system-analysis` 依需要呼叫 `/api-plan`、`/data-plan` 和 `/ui-plan`。
3. `/testplan` 規劃案例。確認後，`/tasks` 拆出可執行的任務。
4. `/implement` 依任務呼叫 `/tdd`，逐案執行紅燈、綠燈與重構，再跑完整驗收。

以 1A2B 的 [004 進場效果](specs/004-grand-entrance-effects/)為例，可以從[測試計畫](specs/004-grand-entrance-effects/testplan.md)追到[實作任務](specs/004-grand-entrance-effects/tasks.md)。根目錄的 [backend](backend/) 和 [frontend](frontend/) 屬於 1A2B。

## 第二題｜四子棋

[四子棋](connect-four/README.md)提供同機雙人、人機和線上雙人三種玩法。程式分為 [Spring Boot 後端](connect-four/backend/)與 [Vue 前端](connect-four/frontend/)。從 [005 基本玩法](specs/005-connect-four/)到 [006 線上對戰](specs/006-connect-four-online-pvp/)、[007 落子回饋](specs/007-connect-four-drop-feedback/)與 [008 終局提示](specs/008-connect-four-finale/)，每個目錄都保留測試計畫與任務。

006 線上對戰曾改寫測試計畫。從[逐案對照](docs/挑戰4/第三題-計畫對照/正式任務對照.md)可查每個現行案例的任務、原始開發紀錄與前後差異。

### 啟動遊戲

安裝 JDK 25、Maven、Node.js 與 npm。線上模式及整合測試另需啟動 Docker 並備妥 Docker Compose。以下各組命令都從專案根目錄開始。

1. 開一個終端機，執行 `cd connect-four/backend`，再執行 `mvn -B spring-boot:run`。
2. 另開終端機，執行 `cd connect-four/frontend`、`npm ci`、`npm run dev`。
3. 開啟 `http://127.0.0.1:5191`，選擇同機雙人或人機對戰。

要玩[線上雙人模式](connect-four/README.md#線上雙人模式)，後端改用 `mvn -B spring-boot:run -Dspring-boot.run.profiles=online`，前端改用 `npm run dev -- --mode online`。用一般與無痕視窗開啟 `http://127.0.0.1:5193`，一人開房，另一人輸入房碼加入。

### 驗證四子棋

後端使用真實 MySQL 容器執行線上整合測試。

```sh
cd connect-four/backend
mvn -B -Ponline-tests clean verify
```

前端先建置，再執行 Node 測試與原模式的 Playwright 測試。

```sh
cd connect-four/frontend
npm ci
npm run build
npx playwright install chromium
node --test test/*.test.js
npx playwright test
```

線上雙頁測試使用獨立的 MySQL。測試結束後停止該服務。

```sh
docker compose -f connect-four/compose.online.yml --profile e2e up -d --wait mysql-e2e
(cd connect-four/frontend && npx playwright test --config playwright.online.config.js)
docker compose -f connect-four/compose.online.yml --profile e2e stop mysql-e2e
```

[最近一次完整驗證](docs/挑戰4/第三題-計畫對照/改善點.md#L50)通過後端 148 項、前端 72 項。各次執行結果與版本見[完成狀況分析](docs/挑戰4/完成狀況分析.md)。

## 第三題｜改進 testplan

對手剛好離線滿 30 秒時，系統可能拒絕落子，卻漏存逾時勝方。若測試先同步再檢查，這次同步就可能把結果補上。我改寫 [testplan](.agents/skills/testplan/)，讓每個候選情境記錄「誰在什麼時候操作、何時檢查，以及由哪個案例負責」。

- [規劃步驟](.agents/skills/testplan/SKILL.md#L20)與[規則](.agents/skills/testplan/rules/測試計劃-格式規範.md#L387)要求選案前釐清結果，合併後逐列反查。
- [樣板](.agents/skills/testplan/templates/testplan.md#L11)、[範例](.agents/skills/testplan/templates/testplan.example.md#L12)與[查核腳本](.agents/skills/testplan/scripts/check_testplan.py#L445)保留並檢查候選情境的去向。
- [客製化說明](docs/挑戰4/第三題-客製化說明.md)與[計畫對照](docs/挑戰4/第三題-計畫對照/)記錄實際成效與限制。原稿完整保留 25/42 個舊案，人工補強後才達 42/42。

## 繳交狀態

[六項繳交證據](docs/挑戰4/完成狀況分析.md#六項繳交證據)已備妥，兩支影片已上傳至 YouTube，見[影片導覽](#影片導覽)。課程平台的提交狀態尚未確認。

---

## 官方宣告（以下區塊請保留）

本 repo 為[水球軟體學院](https://world.waterballsa.tw)《AI x BDD：規格驅動全自動化開發術》課程的學員產出，用於公告課程中道館作業的展示，並依[官方 Template](https://github.com/AI-x-BDD/aixbdd-skill-homework-template) 建立。

《AI x BDD：規格驅動全自動化開發術》課程四大特色：

1. **【軟工方法論＋結果導向】**
   只談 AI coding 不談軟工方法論，是不學無術！課程中強調結果導向的開發方法：只要訂好驗收標準，就可以 One-Shot 開發到位！
2. **【最完整的 SDD 概念與實作】**
   市面上最完整的 SDD 課程，一次教你 Skills、SDD、TDD、BDD 的知識與實踐，輕鬆實踐高效可靠全自動開發。
3. **【企業級實戰導入】**
   用企業級實踐導入高規格，不只學會工具，更知道如何舉一反三完全客製化企業專案需求。
4. **【課程教學方式與物超所值】**
   這是一堂理論、實務跟實戰三者兼具的 SDD 線上課程，用工作坊級別的學習體驗，不是只是教概念，而是直接帶著做！

[了解更多課程內容說明](https://waterballs.tw/Ghl6O)

## 開源專案：AI x BDD

水球老師把這套 AI x BDD 的方法論做成開源 pipeline skill：把產品迭代寫成 Gherkin，再一路帶到 RED → GREEN → REFACTOR。

覺得有幫助，歡迎給它一顆 Star：

[![Star Waterball-Software-Academy/aixbdd](https://img.shields.io/github/stars/Waterball-Software-Academy/aixbdd?style=social)](https://github.com/Waterball-Software-Academy/aixbdd)

## 相關問題洽詢管道

1. [水球軟體學院 LINE 官方帳號](https://lin.ee/STIsOLZ)
2. 客服信箱：[support@waterballsa.tw](mailto:support@waterballsa.tw)
3. [水球軟體學院（社群）Discord](https://discord.gg/Ymjz7NmZXn)

---

© 2026 水球球特務有限公司版權所有，侵害必究。
