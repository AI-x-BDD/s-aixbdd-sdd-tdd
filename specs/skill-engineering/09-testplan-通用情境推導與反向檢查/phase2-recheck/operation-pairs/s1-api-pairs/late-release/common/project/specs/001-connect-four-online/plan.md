# Implementation Plan: 四子棋線上雙人對戰

**Branch**: `001-connect-four-online` | **Date**: 2026-12-14 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/001-connect-four-online/spec.md`

## Project Structure

### Documentation (this feature)

```text
specs/001-connect-four-online/  # 四子棋線上對戰的規劃成果
├── spec.md                   # 可觀察行為與驗收需求
├── checklists/requirements.md # 規格品質自查
├── research.md               # 選型、可用證據與驗證計畫
├── techstack.md              # 技術堆疊總覽
├── plan.md                   # 界面責任與安排
├── progress.md               # 閘門與工作進度
├── decisions.md              # 代理決策與依據
├── data/                     # MySQL 資料規劃
│   └── data-model.dbml       # 資料表、欄位與約束
├── contracts/                # REST 合約
│   └── openapi.yaml          # HTTP 請求、回應與錯誤
└── ui/                       # 畫面規劃與雛形
    ├── plan.md               # 操作、視覺和狀態
    └── index.html            # 可互動雛形入口
```

### Source Code (repository root)

```text
connect-four/                     # 四子棋 Web 應用根
├── compose.yaml                  # 固定開發 MySQL，測試以隔離容器啟動
├── backend/                      # Spring Boot API 與規則
│   ├── pom.xml                   # Maven 依賴及測試覆蓋設定
│   └── src/                      # 生產程式與測試樹
│       ├── main/                 # HTTP、領域與持久化
│       │   ├── java/tw/connectfour/ # controller、service、domain、persistence
│       │   └── resources/        # 開發／隔離設定與 db/migration
│       └── test/java/tw/connectfour/ # 公開規則與真 MySQL、HTTP 測試
└── frontend/                     # Vue 畫面與 Vite 建置
    ├── package.json              # 依賴和測試指令
    ├── vite.config.js            # 同源代理與開發／測試埠
    ├── src/                      # 模式入口、畫面、API 與狀態協調
    └── tests/                    # Node 狀態測試及 Playwright Chromium 驗收
```

**Structure Decision**: Java 後端集中判定棋局與房內權限，Vue 前端負責操作、同步與提示，資料遷移隨後端交付。後端公開規則與 HTTP 可各自測試；前端單元測試同步狀態，雙頁測試接真後端。持久化、HTTP、前端協調的責任及依賴依 research.md §1–4。

## 分析流程規劃

### 系統介面盤點

本次需求涉及 3 種技術端點：前端、後端、資料庫，共盤出 12 個介面。

| 編號 | 介面 | 端點類型 | 需求依據 |
| --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | US1；FR-001、FR-002、FR-003、FR-007、FR-017、FR-018 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | US1；FR-004、FR-005、FR-006、FR-018、NFR-001、SC-001、SC-002 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | US2；FR-008、FR-009、FR-010、FR-011、SC-004 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | US3；FR-012、FR-013、FR-014、SC-005 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | US1；FR-001、FR-002、FR-003、FR-016 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | US1；FR-004、FR-005、FR-006、FR-016、SC-001、SC-003 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | US1、US2；FR-004、FR-007、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、NFR-001、SC-002、SC-004 |
| B4 | 房內訊息 | 後端（前端 → 後端） | US3；FR-012、FR-013、FR-014、FR-016、SC-005 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | US1～US3；FR-001、FR-002、FR-003、FR-007、FR-015、FR-016 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | US1、US2；FR-003、FR-005、FR-006、FR-008、FR-010、FR-015、FR-016、SC-003 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | US2；FR-009、FR-010、FR-011、FR-015、SC-004 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | US3；FR-012、FR-013、FR-015、FR-016、SC-005 |

B3 同步與定時評估共用同一房間交易。定時評估的輸入為 `Clock` 目前時間與未裁定房間識別。輸出為已提交的暫離或逾時狀態與必要的唯一終局。資料存取錯誤回滾該房交易，下一次同步或定時評估按尚未改變的在線時間重新判定。

### 分析流程安排

本次規劃 2 個 Wave。

**Wave 1：前端、資料庫（2 個 Sub-agent 平行分析）**

- 涵蓋介面：F1、F2、F3、F4；D1、D2、D3、D4
- 排序理由：畫面行為可從需求直接確認。資料生命週期與約束由需求、時間規則及技術研究決定，與畫面呈現無相互依賴。

**Wave 2：後端**

- 涵蓋介面：B1、B2、B3、B4
- 依賴：Wave 1 的 F1～F4 界定操作和畫面狀態；D1～D4 界定可供回傳的資料欄位、生命週期與交易約束。
- 排序理由：HTTP 合約應配合畫面操作及持久化規則。同步為房內可觀察狀態，無獨立通知端點。
