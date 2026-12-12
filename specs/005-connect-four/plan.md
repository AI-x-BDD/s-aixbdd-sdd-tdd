# Implementation Plan: 四子棋 MVP

**Branch**: `005-connect-four` | **Date**: 2026-12-13 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/005-connect-four/spec.md`

## Project Structure

### Documentation (this feature)

```text
specs/005-connect-four/      # 本功能的規格及設計
├── spec.md                  # 兩種對局模式的需求與驗收情境
├── checklists/              # 規格品質查核
│   └── requirements.md      # 需求規格審查結果
├── research.md              # 選型、環境、服務埠與測試命令
├── techstack.md             # 採用的技術與排除項目
├── plan.md                  # 介面盤點與分析流程
├── contracts/               # HTTP 合約
│   └── openapi.yaml         # 建立、查詢及落子介面
└── ui/                      # 畫面與操作設計
    ├── plan.md              # 視覺、操作、狀態與錯誤回饋
    └── index.html           # 可互動雛形入口
```

### Source Code (repository root)

```text
connect-four/                                   # 四子棋獨立專案
├── .gitignore                                  # 排除建置與測試產物
├── backend/                                    # 判定規則與提供 HTTP
│   ├── pom.xml                                 # Maven、Spring Boot、JUnit 5、JaCoCo
│   └── src/                                    # Java 原始碼與測試
│       ├── main/                               # 伺服器程式與設定
│       │   ├── java/tw/connectfour/            # 後端套件
│       │   │   ├── ConnectFourApplication.java # Spring Boot 啟動入口
│       │   │   ├── controller/                 # JSON 與 HTTP 狀態
│       │   │   │   ├── GameController.java     # 對局的 REST 操作
│       │   │   │   └── HealthController.java   # Setup 與 E2E 程序就緒
│       │   │   ├── service/                    # 對局記憶體、期限與序列化落子
│       │   │   │   └── GameService.java        # 管理對局狀態與單局操作
│       │   │   └── domain/                     # 棋盤、回合、結果與機器人
│       │   │       ├── Board.java              # 格位與重力
│       │   │       ├── Game.java               # 玩家輪替與結果
│       │   │       └── RobotStrategy.java      # 模擬與選擇欄位
│       │   └── resources/application.properties # 本機伺服器設定
│       └── test/java/tw/connectfour/            # 純 Java 與真實 HTTP 測試
│           ├── ApplicationSmokeTest.java       # Maven 與後端健康煙霧測試
│           ├── BoardTest.java                  # 純 Java 重力落點與堆疊測試
│           ├── GameTest.java                   # 純 Java 回合與勝負測試
│           ├── RobotStrategyTest.java           # 純 Java 機器人測試
│           └── GameHttpTest.java                # 真實 HTTP 合約測試
└── frontend/                                   # 選模式與對局互動
    ├── package.json                            # Vue、Vite、Playwright 與 npm 指令
    ├── package-lock.json                       # npm 依賴鎖檔
    ├── index.html                               # Vue 掛載入口
    ├── vite.config.js                           # 開發及 E2E 的 /api 代理
    ├── playwright.config.js                     # 起兩個程序並以 Chromium 驗證
    ├── src/                                     # 頁面、元件與 API 呼叫
    │   ├── main.js                              # 啟動 Vue
    │   ├── App.vue                              # 選單、對局與結算切換
    │   ├── gameApi.js                            # REST 呼叫與錯誤轉譯
    │   └── components/                          # 棋盤及玩家卡
    │       └── GameBoard.vue                     # 棋格、欄位與動畫
    └── e2e/                                      # 瀏覽器端對端測試
        ├── smoke.spec.js                         # 代理與 Chromium 煙霧測試
        └── game.spec.js                          # 兩模式的 Journey 與畫面 Slice
```

**Structure Decision**: 依 research §1～§5 使用 `connect-four/backend` 與 `connect-four/frontend` 隔離專案。Spring Boot 負責領域規則與程序內記憶體。Vue 依 HTTP 回應顯示狀態並處理預覽與動畫。E2E 的 Vite 開發伺服器經 proxy 連同次測試啟動的 Spring Boot。獨立瀏覽器頁面不保存舊局 ID。

## 分析流程規劃

### 系統介面盤點

本次需求涉及 2 種技術端點：前端、後端，共盤出 6 個介面。

| 編號 | 介面 | 端點類型 | 需求依據 |
| --- | --- | --- | --- |
| F1 | 模式選單與開局 | 前端（使用者 → 前端） | US1 情境 1、US2 情境 1、13～14；FR-001、FR-003、FR-006、FR-010 |
| F2 | 棋盤、落點預覽及玩家狀態 | 前端（使用者 → 前端） | US1 情境 6、US2 情境 2～10；FR-002、FR-004、FR-005、FR-007；SC-001、SC-002 |
| F3 | 對局結果、重新開始與再玩 | 前端（使用者 → 前端） | US1 情境 6～7、US2 情境 11～12；FR-008、FR-009；SC-003 |
| B1 | 建立同模式或不同模式的空局 | 後端（前端 → 後端） | US1 情境 1、7、US2 情境 1、11～14；FR-001、FR-003、FR-006、FR-009、FR-010 |
| B2 | 查詢目前對局快照 | 後端（前端 → 後端） | FR-004、FR-005、FR-007、FR-008；研究 §4 |
| B3 | 落子、機器人回手與結算 | 後端（前端 → 後端） | US1 情境 2～6、US2 情境 2～9、12；FR-002、FR-003、FR-004、FR-005、FR-007、FR-008 |

### 分析流程安排

本次規劃 1 個 Wave。

**Wave 1：前端、後端（2 個 Sub-agent 平行分析）**

- 涵蓋介面：F1、F2、F3；B1、B2、B3
- 排序理由：手冊已詳列畫面操作，研究 §4 已定義 REST 回傳快照及落點序列。前端使用本地模擬資料驗證雛形，後端可使用 spec 與相同的決策設計合約。兩者的產出沒有先後依賴。
